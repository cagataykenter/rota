"""Multi-modal campus simulation model.

Extends the campus simulation to support 5 transport modes
(walk, bicycle, scooter, shuttle, car) with persona-aware
mode choice via the delta matrix.
"""

from __future__ import annotations

from collections import Counter
from typing import Any

import mesa
import networkx as nx
import numpy as np

from src.agents.demand import Trip, generate_daily_trips
from src.core.multimodal_graph import build_multimodal_graph, load_infrastructure
from src.core.persona import PersonaProfile, derive_multimodal_weights
from src.routing.multimodal_pathfinding import (
    MultiModalRouteResult,
    find_multimodal_routes,
)

# ---------------------------------------------------------------------------
# Multi-modal student agent
# ---------------------------------------------------------------------------


class MultiModalStudentAgent(mesa.Agent):
    """A student agent that routes using multi-modal transport."""

    def __init__(
        self,
        model: MultiModalCampusModel,
        persona: PersonaProfile,
        trips: list[Trip],
    ) -> None:
        super().__init__(model)
        self.persona = persona
        self.trips = trips
        self.current_trip_idx = 0

        # Pre-compute weights and mode preferences once
        self.weights, self.mode_prefs = derive_multimodal_weights(persona)

        # Aggregate tracking (no full route storage for memory)
        self.total_time: float = 0.0
        self.total_distance: float = 0.0
        self.total_co2_g: float = 0.0
        self.total_transfers: int = 0
        self.alignment_scores: list[float] = []
        self.mode_counts: Counter[str] = Counter()
        self.n_completed: int = 0

    @property
    def active(self) -> bool:
        return self.current_trip_idx < len(self.trips)

    @property
    def current_trip(self) -> Trip | None:
        if self.current_trip_idx < len(self.trips):
            return self.trips[self.current_trip_idx]
        return None

    def step(self) -> None:
        """Execute one step: route if departure time reached."""
        trip = self.current_trip
        if trip is None:
            return

        if self.model.current_minute < trip.departure_minute:
            return

        self._execute_trip(trip)
        self.current_trip_idx += 1

    def _execute_trip(self, trip: Trip) -> None:
        """Find multi-modal route and record metrics."""
        routes = find_multimodal_routes(
            self.model.mm_graph,
            trip.origin_node,
            trip.dest_node,
            self.persona,
            mode_prefs=self.mode_prefs,
            k=1,
        )
        if not routes:
            return

        r = routes[0]
        self.total_time += r.total_time_s
        self.total_distance += r.total_distance_m
        self.total_co2_g += r.co2_total_g
        self.total_transfers += r.transfer_count
        self.alignment_scores.append(r.alignment_score)
        self.n_completed += 1

        for mode in r.modes_used:
            self.mode_counts[mode] += 1

    @property
    def primary_mode(self) -> str:
        """Most frequently used mode across all trips."""
        if not self.mode_counts:
            return "walk"
        return self.mode_counts.most_common(1)[0][0]


# ---------------------------------------------------------------------------
# Multi-modal campus model
# ---------------------------------------------------------------------------


class MultiModalCampusModel(mesa.Model):
    """Mesa campus model with multi-modal transport.

    Builds a 5-layer transport graph and routes agents using
    persona-weighted mode preferences.
    """

    def __init__(
        self,
        walk_graph: nx.MultiDiGraph,
        personas: list[PersonaProfile],
        *,
        infrastructure: dict | None = None,
        trips_per_agent: int = 3,
        seed: int | None = None,
    ) -> None:
        super().__init__()
        self.walk_graph = walk_graph
        self.current_minute = 7 * 60  # start at 07:00

        # Build multi-modal graph once
        if infrastructure is None:
            infrastructure = load_infrastructure()
        self.mm_graph = build_multimodal_graph(walk_graph, infrastructure)

        # Generate trips from walk graph (zone snapping needs MultiDiGraph)
        rng = np.random.default_rng(seed)
        all_trips = generate_daily_trips(
            walk_graph,
            n_agents=len(personas),
            trips_per_agent=trips_per_agent,
            rng=rng,
        )

        trips_by_agent: dict[int, list[Trip]] = {}
        for trip in all_trips:
            trips_by_agent.setdefault(trip.agent_id, []).append(trip)

        # Create agents
        for i, persona in enumerate(personas):
            agent_trips = trips_by_agent.get(i, [])
            MultiModalStudentAgent(self, persona, agent_trips)

        # Data collector
        self.datacollector = mesa.DataCollector(
            model_reporters={
                "active_agents": _count_active,
                "completed_trips": _count_completed,
                "avg_alignment": _avg_alignment,
                "avg_co2_g": _avg_co2,
                "walk_pct": lambda m: _mode_pct(m, "walk"),
                "bicycle_pct": lambda m: _mode_pct(m, "bicycle"),
                "scooter_pct": lambda m: _mode_pct(m, "scooter"),
                "shuttle_pct": lambda m: _mode_pct(m, "shuttle"),
                "car_pct": lambda m: _mode_pct(m, "car"),
            },
        )

    def step(self) -> None:
        """Advance simulation by 1 minute."""
        self.agents.do("step")
        self.datacollector.collect(self)
        self.current_minute += 1

    @property
    def finished(self) -> bool:
        return all(not a.active for a in self.agents)

    def run_day(self, end_minute: int = 19 * 60) -> None:
        """Run the simulation for a full day."""
        while self.current_minute <= end_minute:
            self.step()
            if self.finished:
                break

    def get_results_summary(self) -> dict[str, Any]:
        """Return aggregate results including multi-modal metrics."""
        agents = list(self.agents)
        return _build_summary(agents)


# ---------------------------------------------------------------------------
# Data collector helpers
# ---------------------------------------------------------------------------


def _count_active(model: MultiModalCampusModel) -> int:
    return sum(1 for a in model.agents if a.active)


def _count_completed(model: MultiModalCampusModel) -> int:
    return sum(a.n_completed for a in model.agents)


def _avg_alignment(model: MultiModalCampusModel) -> float:
    scores = []
    for a in model.agents:
        scores.extend(a.alignment_scores)
    return float(np.mean(scores)) if scores else 0.0


def _avg_co2(model: MultiModalCampusModel) -> float:
    completed = [a for a in model.agents if a.n_completed > 0]
    if not completed:
        return 0.0
    return float(np.mean([a.total_co2_g / a.n_completed for a in completed]))


def _mode_pct(model: MultiModalCampusModel, mode: str) -> float:
    total = sum(sum(a.mode_counts.values()) for a in model.agents)
    if total == 0:
        return 0.0
    mode_total = sum(a.mode_counts.get(mode, 0) for a in model.agents)
    return mode_total / total


def _build_summary(agents: list) -> dict[str, Any]:
    """Build results dict from agent list."""
    times = [a.total_time for a in agents if a.n_completed > 0]
    distances = [a.total_distance for a in agents if a.n_completed > 0]
    co2s = [a.total_co2_g for a in agents if a.n_completed > 0]
    alignments = []
    for a in agents:
        alignments.extend(a.alignment_scores)

    # Mode split
    total_modes = Counter()
    for a in agents:
        total_modes.update(a.mode_counts)
    grand_total = sum(total_modes.values()) or 1
    mode_split = {m: c / grand_total for m, c in total_modes.items()}

    completed = sum(a.n_completed for a in agents)
    total_trips = sum(len(a.trips) for a in agents)
    total_transfers = sum(a.total_transfers for a in agents)

    return {
        "n_agents": len(agents),
        "total_trips": total_trips,
        "completed_trips": completed,
        "completion_rate": completed / total_trips if total_trips > 0 else 0,
        "avg_time_s": float(np.mean(times)) if times else 0,
        "std_time_s": float(np.std(times)) if times else 0,
        "avg_distance_m": float(np.mean(distances)) if distances else 0,
        "avg_alignment": float(np.mean(alignments)) if alignments else 0,
        "std_alignment": float(np.std(alignments)) if alignments else 0,
        "avg_co2_g": float(np.mean(co2s)) if co2s else 0,
        "avg_transfers": total_transfers / completed if completed > 0 else 0,
        "mode_split": mode_split,
    }
