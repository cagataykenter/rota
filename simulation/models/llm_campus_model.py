"""Mesa campus model with LLM re-ranking integration.

Extends CampusModel with optional LLM re-ranking via group-and-distill
strategy: one LLM call per (archetype, context) pair.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

import mesa
import networkx as nx
import numpy as np

from src.agents.demand import Trip, generate_daily_trips
from src.core.classifier import ClassificationResult, PersonaClassifier
from src.core.persona import PersonaProfile, derive_weights
from src.llm.cache import ReRankCache
from src.llm.context import generate_simulation_context
from src.llm.reranker import RankedRoute, RouteReRanker, RoutingContext
from src.routing.pathfinding import (
    RouteResult,
    compute_graph_stats,
    find_shortest_path,
    find_top_k_paths,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# LLM-aware student agent
# ---------------------------------------------------------------------------


class LLMStudentAgent(mesa.Agent):
    """Student agent with optional LLM re-ranking of routes."""

    def __init__(
        self,
        model: LLMCampusModel,
        persona: PersonaProfile,
        classification: ClassificationResult,
        trips: list[Trip],
    ) -> None:
        super().__init__(model)
        self.persona = persona
        self.classification = classification
        self.trips = trips
        self.weights = derive_weights(persona)
        self.current_trip_idx = 0

        # Tracking
        self.completed_routes: list[RouteResult] = []
        self.total_walk_time: float = 0.0
        self.total_distance: float = 0.0
        self.alignment_scores: list[float] = []
        self.llm_reranked: int = 0

    @property
    def active(self) -> bool:
        return self.current_trip_idx < len(self.trips)

    @property
    def current_trip(self) -> Trip | None:
        if self.current_trip_idx < len(self.trips):
            return self.trips[self.current_trip_idx]
        return None

    def step(self) -> None:
        trip = self.current_trip
        if trip is None:
            return

        if self.model.current_minute < trip.departure_minute:
            return

        model: LLMCampusModel = self.model  # type: ignore[assignment]

        if model.use_llm:
            route = self._route_with_llm(trip, model)
        else:
            route = find_shortest_path(
                model.graph,
                trip.origin_node,
                trip.dest_node,
                self.persona,
                weights=self.weights,
                graph_stats=model.graph_stats,
            )

        if route is not None:
            self.completed_routes.append(route)
            self.total_walk_time += route.total_walk_time_s
            self.total_distance += route.total_length_m
            self.alignment_scores.append(1.0 - route.persona_cost)

        self.current_trip_idx += 1

    def _route_with_llm(
        self,
        trip: Trip,
        model: LLMCampusModel,
    ) -> RouteResult | None:
        """Route with LLM re-ranking using group-and-distill cache."""
        # Get top-K candidates
        candidates = find_top_k_paths(
            model.graph,
            trip.origin_node,
            trip.dest_node,
            self.persona,
            k=model.top_k,
            graph_stats=model.graph_stats,
        )

        if not candidates:
            return None

        if len(candidates) == 1:
            return candidates[0]

        # Check cache for this (archetype, context) pair
        context = model.current_context
        archetype_name = self.classification.archetype.name
        cached = model.cache.get(archetype_name, context)

        if cached is not None:
            # Apply cached re-ranking order to current candidates
            return _apply_reranking(candidates, cached)

        # Cache miss — need LLM call
        ranked = model.call_llm_sync(
            candidates,
            self.persona,
            self.classification.archetype,
            context,
        )

        if ranked:
            model.cache.put(archetype_name, context, ranked)
            self.llm_reranked += 1
            return _apply_reranking(candidates, ranked)

        # Fallback: return best A* candidate
        return candidates[0]


def _apply_reranking(
    candidates: list[RouteResult],
    ranked: list[RankedRoute],
) -> RouteResult:
    """Apply LLM ranking to candidates, return the top-ranked route."""
    if not ranked:
        return candidates[0]

    # Find highest-scored route that exists in candidates
    for r in sorted(ranked, key=lambda x: x.score, reverse=True):
        if 0 <= r.original_rank < len(candidates):
            return candidates[r.original_rank]

    return candidates[0]


# ---------------------------------------------------------------------------
# LLM-aware campus model
# ---------------------------------------------------------------------------


class LLMCampusModel(mesa.Model):
    """Campus model with LLM re-ranking integration."""

    def __init__(
        self,
        graph: nx.MultiDiGraph,
        personas: list[PersonaProfile],
        *,
        trips_per_agent: int = 3,
        use_llm: bool = True,
        top_k: int = 5,
        weather: str | None = None,
        seed: int | None = None,
        reranker: RouteReRanker | None = None,
    ) -> None:
        super().__init__()
        self.graph = graph
        self.graph_stats = compute_graph_stats(graph)
        self.use_llm = use_llm
        self.top_k = top_k
        self.current_minute = 7 * 60

        self._rng = np.random.default_rng(seed)
        self._weather = weather
        self._reranker = reranker or RouteReRanker()
        self.cache = ReRankCache()
        self.llm_calls = 0

        # Classifier
        classifier = PersonaClassifier.default()

        # Generate trips
        all_trips = generate_daily_trips(
            graph,
            n_agents=len(personas),
            trips_per_agent=trips_per_agent,
            rng=self._rng,
        )

        trips_by_agent: dict[int, list[Trip]] = {}
        for trip in all_trips:
            trips_by_agent.setdefault(trip.agent_id, []).append(trip)

        # Create agents with classification
        for i, persona in enumerate(personas):
            agent_trips = trips_by_agent.get(i, [])
            classification = classifier.classify(persona)
            LLMStudentAgent(self, persona, classification, agent_trips)

        # Context for current step
        self.current_context = generate_simulation_context(
            self.current_minute,
            rng=self._rng,
            weather_override=self._weather,
        )

        # Data collector
        self.datacollector = mesa.DataCollector(
            model_reporters={
                "active_agents": lambda m: sum(1 for a in m.agents if a.active),
                "completed_trips": lambda m: sum(len(a.completed_routes) for a in m.agents),
                "avg_alignment": _avg_alignment,
                "llm_calls": lambda m: m.llm_calls,
                "cache_hit_rate": lambda m: m.cache.hit_rate,
            },
        )

    def step(self) -> None:
        # Update context every hour
        if self.current_minute % 60 == 0:
            self.current_context = generate_simulation_context(
                self.current_minute,
                rng=self._rng,
                weather_override=self._weather,
            )

        self.agents.do("step")
        self.datacollector.collect(self)
        self.current_minute += 1

    @property
    def finished(self) -> bool:
        return all(not a.active for a in self.agents)

    def run_day(self, end_minute: int = 19 * 60) -> None:
        while self.current_minute <= end_minute:
            self.step()
            if self.finished:
                break

    def call_llm_sync(
        self,
        routes: list[RouteResult],
        persona: PersonaProfile,
        archetype: Any,
        context: RoutingContext,
    ) -> list[RankedRoute]:
        """Synchronous LLM re-ranking call for simulation."""
        self.llm_calls += 1
        try:
            result = asyncio.run(self._reranker.rerank(routes, persona, archetype, context))
            return result.ranked_routes
        except Exception:
            logger.warning("LLM call failed, falling back to A* ranking")
            return []

    def get_results_summary(self) -> dict[str, Any]:
        agents = list(self.agents)
        walk_times = [a.total_walk_time for a in agents if a.total_walk_time > 0]
        alignments: list[float] = []
        for a in agents:
            alignments.extend(a.alignment_scores)

        return {
            "n_agents": len(agents),
            "total_trips": sum(len(a.trips) for a in agents),
            "completed_trips": sum(len(a.completed_routes) for a in agents),
            "avg_walk_time_s": float(np.mean(walk_times)) if walk_times else 0,
            "std_walk_time_s": float(np.std(walk_times)) if walk_times else 0,
            "avg_alignment": float(np.mean(alignments)) if alignments else 0,
            "std_alignment": float(np.std(alignments)) if alignments else 0,
            "llm_calls": self.llm_calls,
            "cache_hit_rate": self.cache.hit_rate,
            "cache_size": self.cache.size,
        }


def _avg_alignment(model: LLMCampusModel) -> float:
    scores: list[float] = []
    for a in model.agents:
        scores.extend(a.alignment_scores)
    return float(np.mean(scores)) if scores else 0.0
