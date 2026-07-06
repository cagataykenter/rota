"""Unit tests for LLM-aware campus simulation model."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import networkx as nx
import numpy as np

from simulation.models.llm_campus_model import (
    LLMCampusModel,
    _apply_reranking,
    _avg_alignment,
)
from src.core.persona import generate_synthetic_personas
from src.llm.reranker import RankedRoute, ReRankResult, RoutingContext
from src.routing.pathfinding import RouteResult

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def _make_simple_graph() -> nx.MultiDiGraph:
    """Create a small connected graph for model testing."""
    G = nx.MultiDiGraph()
    coords = [
        (29.050, 41.084),
        (29.049, 41.084),
        (29.044, 41.087),
        (29.045, 41.087),
        (29.051, 41.089),
        (29.042, 41.086),
        (29.043, 41.088),
        (29.047, 41.085),
        (29.051, 41.083),
        (29.050, 41.079),
        (29.042, 41.090),
    ]
    for i, (x, y) in enumerate(coords):
        G.add_node(i, x=x, y=y, elevation=10.0)

    for i in range(len(coords)):
        for j in range(len(coords)):
            if i != j:
                G.add_edge(
                    i,
                    j,
                    key=0,
                    length=200.0,
                    walk_time_s=160.0,
                    grade=0.05,
                    highway="footway",
                    scenic_score=0.5,
                    crowding_level=0.3,
                    weather_exposure=0.9,
                    safety_lighting=0.5,
                )
    G.graph["crs"] = "EPSG:4326"
    return G


def _make_route_result(
    path: list[int] | None = None,
    cost: float = 0.5,
) -> RouteResult:
    """Create a minimal RouteResult for testing."""
    from src.core.cost_function import RouteAttributes

    return RouteResult(
        path=path or [0, 1, 2],
        total_length_m=400.0,
        total_walk_time_s=320.0,
        total_elevation_gain_m=5.0,
        avg_scenic_score=0.5,
        steps_count=0,
        attributes=RouteAttributes(
            travel_time=0.5,
            scenic_score=0.5,
            elevation_gain=0.3,
            reliability=0.8,
            carbon_emission=0.2,
            crowding_level=0.3,
            weather_exposure=0.9,
            safety_lighting=0.5,
        ),
        persona_cost=cost,
    )


# ---------------------------------------------------------------------------
# _apply_reranking
# ---------------------------------------------------------------------------


class TestApplyReranking:
    def test_returns_highest_scored_route(self) -> None:
        candidates = [
            _make_route_result([0, 1], cost=0.8),
            _make_route_result([0, 2, 1], cost=0.5),
            _make_route_result([0, 3, 1], cost=0.3),
        ]
        ranked = [
            RankedRoute(original_rank=2, new_rank=0, score=0.95, justification="best"),
            RankedRoute(original_rank=0, new_rank=1, score=0.60, justification="ok"),
            RankedRoute(original_rank=1, new_rank=2, score=0.40, justification="worst"),
        ]
        result = _apply_reranking(candidates, ranked)
        assert result is candidates[2]  # original_rank=2 has highest score

    def test_empty_ranked_returns_first_candidate(self) -> None:
        candidates = [_make_route_result([0, 1], cost=0.5)]
        result = _apply_reranking(candidates, [])
        assert result is candidates[0]

    def test_invalid_rank_skipped(self) -> None:
        candidates = [_make_route_result([0, 1], cost=0.5)]
        ranked = [
            RankedRoute(original_rank=99, new_rank=0, score=0.9, justification="bad idx"),
            RankedRoute(original_rank=0, new_rank=1, score=0.5, justification="ok"),
        ]
        result = _apply_reranking(candidates, ranked)
        assert result is candidates[0]


# ---------------------------------------------------------------------------
# _avg_alignment
# ---------------------------------------------------------------------------


class TestAvgAlignment:
    def test_returns_zero_when_no_scores(self) -> None:
        model = MagicMock()
        agent = MagicMock()
        agent.alignment_scores = []
        model.agents = [agent]
        assert _avg_alignment(model) == 0.0

    def test_computes_mean_across_agents(self) -> None:
        model = MagicMock()
        a1 = MagicMock()
        a1.alignment_scores = [0.8, 0.6]
        a2 = MagicMock()
        a2.alignment_scores = [0.4]
        model.agents = [a1, a2]
        result = _avg_alignment(model)
        assert abs(result - 0.6) < 1e-6


# ---------------------------------------------------------------------------
# LLMCampusModel creation (use_llm=False to avoid OpenAI)
# ---------------------------------------------------------------------------


class TestLLMCampusModelCreation:
    def test_creates_correct_number_of_agents(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(5, rng=np.random.default_rng(42))
        model = LLMCampusModel(G, personas, use_llm=False, seed=42)
        assert len(list(model.agents)) == 5

    def test_initial_state(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(3, rng=np.random.default_rng(42))
        model = LLMCampusModel(G, personas, use_llm=False, seed=42)
        assert model.current_minute == 7 * 60
        assert model.llm_calls == 0
        assert model.use_llm is False
        assert model.cache.size == 0

    def test_finished_before_any_steps(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(3, rng=np.random.default_rng(42))
        model = LLMCampusModel(G, personas, use_llm=False, seed=42)
        # Agents have trips, so not finished yet
        assert model.finished is False


# ---------------------------------------------------------------------------
# LLMCampusModel stepping (no LLM)
# ---------------------------------------------------------------------------


class TestLLMCampusModelStep:
    def test_step_increments_minute(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(3, rng=np.random.default_rng(42))
        model = LLMCampusModel(G, personas, use_llm=False, seed=42)
        start = model.current_minute
        model.step()
        assert model.current_minute == start + 1

    def test_data_collector_records_steps(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(5, rng=np.random.default_rng(42))
        model = LLMCampusModel(G, personas, use_llm=False, seed=42)
        for _ in range(10):
            model.step()
        df = model.datacollector.get_model_vars_dataframe()
        assert len(df) == 10

    def test_run_day_completes(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(5, rng=np.random.default_rng(42))
        model = LLMCampusModel(G, personas, use_llm=False, seed=42)
        model.run_day()
        assert model.finished or model.current_minute > 19 * 60

    def test_agents_complete_trips_without_llm(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(5, rng=np.random.default_rng(42))
        model = LLMCampusModel(G, personas, use_llm=False, seed=42)
        model.run_day()
        summary = model.get_results_summary()
        assert summary["completed_trips"] > 0
        assert summary["llm_calls"] == 0


# ---------------------------------------------------------------------------
# LLMCampusModel with mocked LLM
# ---------------------------------------------------------------------------


class TestLLMCampusModelWithMockedLLM:
    def test_call_llm_sync_increments_counter(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(3, rng=np.random.default_rng(42))
        mock_reranker = MagicMock()
        mock_result = ReRankResult(
            ranked_routes=[
                RankedRoute(0, 0, 0.9, "best for persona"),
            ],
            model="gpt-4o-mini",
            prompt_tokens=100,
            completion_tokens=50,
            raw_response='{"rankings":[]}',
        )
        mock_reranker.rerank = AsyncMock(return_value=mock_result)

        model = LLMCampusModel(
            G,
            personas,
            use_llm=True,
            seed=42,
            reranker=mock_reranker,
        )
        routes = [_make_route_result()]
        persona = personas[0]
        archetype = MagicMock()
        context = RoutingContext(
            weather="sunny",
            temperature_c=25.0,
            time_of_day="10:00",
            is_dark=False,
        )
        result = model.call_llm_sync(routes, persona, archetype, context)
        assert model.llm_calls == 1
        assert len(result) == 1

    def test_call_llm_sync_fallback_on_error(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(3, rng=np.random.default_rng(42))
        mock_reranker = MagicMock()
        mock_reranker.rerank = AsyncMock(side_effect=RuntimeError("API down"))

        model = LLMCampusModel(
            G,
            personas,
            use_llm=True,
            seed=42,
            reranker=mock_reranker,
        )
        routes = [_make_route_result()]
        persona = personas[0]
        archetype = MagicMock()
        context = RoutingContext(
            weather="rainy",
            temperature_c=10.0,
            time_of_day="20:00",
            is_dark=True,
        )
        result = model.call_llm_sync(routes, persona, archetype, context)
        assert model.llm_calls == 1
        assert result == []  # fallback returns empty


# ---------------------------------------------------------------------------
# Results summary
# ---------------------------------------------------------------------------


class TestGetResultsSummary:
    def test_summary_fields_present(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(5, rng=np.random.default_rng(42))
        model = LLMCampusModel(G, personas, use_llm=False, seed=42)
        model.run_day()
        summary = model.get_results_summary()
        expected_keys = {
            "n_agents",
            "total_trips",
            "completed_trips",
            "avg_walk_time_s",
            "std_walk_time_s",
            "avg_alignment",
            "std_alignment",
            "llm_calls",
            "cache_hit_rate",
            "cache_size",
        }
        assert expected_keys.issubset(summary.keys())

    def test_summary_agent_count_matches(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(7, rng=np.random.default_rng(42))
        model = LLMCampusModel(G, personas, use_llm=False, seed=42)
        summary = model.get_results_summary()
        assert summary["n_agents"] == 7
