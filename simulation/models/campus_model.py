"""Mesa campus simulation model.

Simulates a day of student movement on the Bogazici campus graph
with persona-weighted route selection.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import mesa
import networkx as nx
import numpy as np

from src.agents.demand import Trip, generate_daily_trips
from src.core.cost_function import compute_route_cost
from src.core.persona import PersonaProfile, derive_weights
from src.routing.pathfinding import (
    GraphStats,
    RouteResult,
    compute_graph_stats,
    find_shortest_path,
)


# ---------------------------------------------------------------------------
# Student agent
# ---------------------------------------------------------------------------

class StudentAgent(mesa.Agent):
    """A student agent with a persona profile that routes on campus."""

    def __init__(
        self,
        model: CampusModel,
        persona: PersonaProfile,
        trips: list[Trip],
    ) -> None:
        super().__init__(model)
        self.persona = persona
        self.trips = trips
        self.weights = derive_weights(persona)
        self.current_trip_idx = 0

        # Tracking
        self.completed_routes: list[RouteResult] = []
        self.total_walk_time: float = 0.0
        self.total_distance: float = 0.0
        self.alignment_scores: list[float] = []

    @property
    def active(self) -> bool:
        """Whether the agent has pending trips."""
        return self.current_trip_idx < len(self.trips)

    @property
    def current_trip(self) -> Trip | None:
        if self.current_trip_idx < len(self.trips):
            return self.trips[self.current_trip_idx]
        return None

    def step(self) -> None:
        """Execute one simulation step (one minute of simulated time).

        Check if it's time to depart for the next trip.
        If so, compute the route and record the result.
        """
        trip = self.current_trip
        if trip is None:
            return

        current_minute = self.model.current_minute
        if current_minute < trip.departure_minute:
            return  # not yet time to depart

        # Time to go — compute route
        route = find_shortest_path(
            self.model.graph,
            trip.origin_node,
            trip.dest_node,
            self.persona,
            weights=self.weights,
            graph_stats=self.model.graph_stats,
        )

        if route is not None:
            self.completed_routes.append(route)
            self.total_walk_time += route.total_walk_time_s
            self.total_distance += route.total_length_m
            self.alignment_scores.append(
                1.0 - route.persona_cost
            )

        self.current_trip_idx += 1


# ---------------------------------------------------------------------------
# Campus model
# ---------------------------------------------------------------------------

class CampusModel(mesa.Model):
    """Agent-based campus simulation model.

    Runs a simulated day (7:00-19:00) where agents depart at scheduled
    times and route across the campus graph.
    """

    def __init__(
        self,
        graph: nx.MultiDiGraph,
        personas: list[PersonaProfile],
        *,
        trips_per_agent: int = 3,
        use_persona_routing: bool = True,
        seed: int | None = None,
    ) -> None:
        super().__init__()
        self.graph = graph
        self.graph_stats = compute_graph_stats(graph)
        self.use_persona_routing = use_persona_routing
        self.current_minute = 7 * 60  # start at 7:00

        # Generate trips
        rng = np.random.default_rng(seed)
        all_trips = generate_daily_trips(
            graph, n_agents=len(personas),
            trips_per_agent=trips_per_agent, rng=rng,
        )

        # Group trips by agent_id
        trips_by_agent: dict[int, list[Trip]] = {}
        for trip in all_trips:
            trips_by_agent.setdefault(trip.agent_id, []).append(trip)

        # Create agents
        for i, persona in enumerate(personas):
            agent_trips = trips_by_agent.get(i, [])
            if use_persona_routing:
                agent = StudentAgent(self, persona, agent_trips)
            else:
                # Utilitarian: all agents use balanced weights
                balanced = PersonaProfile(0.5, 0.5, 0.5, 0.5, 0.5, 0.5)
                agent = StudentAgent(self, balanced, agent_trips)

        # Data collector
        self.datacollector = mesa.DataCollector(
            model_reporters={
                "active_agents": _count_active,
                "completed_trips": _count_completed_trips,
                "avg_walk_time": _avg_walk_time,
                "avg_alignment": _avg_alignment,
            },
            agent_reporters={
                "total_walk_time": "total_walk_time",
                "total_distance": "total_distance",
                "n_completed": lambda a: len(a.completed_routes),
            },
        )

    def step(self) -> None:
        """Advance simulation by 1 minute."""
        self.agents.do("step")
        self.datacollector.collect(self)
        self.current_minute += 1

    @property
    def finished(self) -> bool:
        """Whether all agents have completed all trips."""
        return all(not a.active for a in self.agents)

    def run_day(self, end_minute: int = 19 * 60) -> None:
        """Run the simulation for a full day (7:00 to end_minute)."""
        while self.current_minute <= end_minute:
            self.step()
            if self.finished:
                break

    def get_results_summary(self) -> dict[str, Any]:
        """Return aggregate results for the simulation run."""
        agents = list(self.agents)
        walk_times = [a.total_walk_time for a in agents if a.total_walk_time > 0]
        distances = [a.total_distance for a in agents if a.total_distance > 0]
        alignments = []
        for a in agents:
            alignments.extend(a.alignment_scores)
        completed = sum(len(a.completed_routes) for a in agents)
        total_trips = sum(len(a.trips) for a in agents)

        return {
            "n_agents": len(agents),
            "total_trips": total_trips,
            "completed_trips": completed,
            "completion_rate": completed / total_trips if total_trips > 0 else 0,
            "avg_walk_time_s": np.mean(walk_times) if walk_times else 0,
            "std_walk_time_s": np.std(walk_times) if walk_times else 0,
            "avg_distance_m": np.mean(distances) if distances else 0,
            "avg_alignment": np.mean(alignments) if alignments else 0,
            "std_alignment": np.std(alignments) if alignments else 0,
        }


# ---------------------------------------------------------------------------
# Data collector helpers
# ---------------------------------------------------------------------------

def _count_active(model: CampusModel) -> int:
    return sum(1 for a in model.agents if a.active)


def _count_completed_trips(model: CampusModel) -> int:
    return sum(len(a.completed_routes) for a in model.agents)


def _avg_walk_time(model: CampusModel) -> float:
    times = [a.total_walk_time for a in model.agents if a.total_walk_time > 0]
    return float(np.mean(times)) if times else 0.0


def _avg_alignment(model: CampusModel) -> float:
    scores = []
    for a in model.agents:
        scores.extend(a.alignment_scores)
    return float(np.mean(scores)) if scores else 0.0
