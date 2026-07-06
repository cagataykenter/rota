"""Tests for LLM route re-ranking agent."""

from __future__ import annotations

import json

import pytest

from src.core.classifier import DEFAULT_ARCHETYPES
from src.core.cost_function import RouteAttributes
from src.core.persona import PersonaProfile
from src.llm.reranker import (
    SYSTEM_PROMPT,
    RankedRoute,
    RouteReRanker,
    RoutingContext,
    build_rerank_prompt,
    parse_rerank_response,
)
from src.routing.pathfinding import RouteResult

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def _make_route(
    length: float = 500.0,
    walk_time: float = 400.0,
    elevation: float = 10.0,
    scenic: float = 0.5,
    steps: int = 2,
    cost: float = 0.35,
) -> RouteResult:
    """Create a test RouteResult."""
    return RouteResult(
        path=[1, 2, 3],
        total_length_m=length,
        total_walk_time_s=walk_time,
        total_elevation_gain_m=elevation,
        avg_scenic_score=scenic,
        steps_count=steps,
        attributes=RouteAttributes(
            travel_time=0.4,
            scenic_score=scenic,
            elevation_gain=0.1,
            reliability=0.9,
            carbon_emission=0.05,
            crowding_level=0.4,
            weather_exposure=0.7,
            safety_lighting=0.6,
        ),
        persona_cost=cost,
    )


SAMPLE_PERSONA = PersonaProfile(0.7, 0.4, 0.6, 0.5, 0.8, 0.3)
SAMPLE_ARCHETYPE = DEFAULT_ARCHETYPES[2]  # Anxious Walker

SAMPLE_CONTEXT = RoutingContext(
    weather="rainy",
    temperature_c=12.0,
    time_of_day="20:30",
    is_dark=True,
    campus_events=["Concert at Albert Long Hall"],
    special_notes="Construction near Science Faculty",
)


# ---------------------------------------------------------------------------
# Prompt building
# ---------------------------------------------------------------------------


class TestBuildPrompt:
    def test_prompt_contains_persona_traits(self) -> None:
        routes = [_make_route(), _make_route(length=600)]
        prompt = build_rerank_prompt(routes, SAMPLE_PERSONA, SAMPLE_ARCHETYPE, SAMPLE_CONTEXT)
        assert "O=0.70" in prompt
        assert "N=0.80" in prompt

    def test_prompt_contains_weather(self) -> None:
        routes = [_make_route()]
        prompt = build_rerank_prompt(routes, SAMPLE_PERSONA, SAMPLE_ARCHETYPE, SAMPLE_CONTEXT)
        assert "rainy" in prompt
        assert "12.0" in prompt

    def test_prompt_contains_archetype(self) -> None:
        routes = [_make_route()]
        prompt = build_rerank_prompt(routes, SAMPLE_PERSONA, SAMPLE_ARCHETYPE, SAMPLE_CONTEXT)
        assert "Anxious Walker" in prompt

    def test_prompt_contains_route_data(self) -> None:
        routes = [_make_route(length=500), _make_route(length=700)]
        prompt = build_rerank_prompt(routes, SAMPLE_PERSONA, SAMPLE_ARCHETYPE, SAMPLE_CONTEXT)
        assert "Route 0:" in prompt
        assert "Route 1:" in prompt
        assert "500m" in prompt

    def test_prompt_contains_events(self) -> None:
        routes = [_make_route()]
        prompt = build_rerank_prompt(routes, SAMPLE_PERSONA, SAMPLE_ARCHETYPE, SAMPLE_CONTEXT)
        assert "Concert at Albert Long Hall" in prompt

    def test_prompt_contains_notes(self) -> None:
        routes = [_make_route()]
        prompt = build_rerank_prompt(routes, SAMPLE_PERSONA, SAMPLE_ARCHETYPE, SAMPLE_CONTEXT)
        assert "Construction near Science Faculty" in prompt

    def test_prompt_no_events_section_when_empty(self) -> None:
        ctx = RoutingContext(
            weather="sunny", temperature_c=25.0, time_of_day="10:00", is_dark=False
        )
        routes = [_make_route()]
        prompt = build_rerank_prompt(routes, SAMPLE_PERSONA, SAMPLE_ARCHETYPE, ctx)
        assert "Events:" not in prompt

    def test_prompt_format_correct_json_template(self) -> None:
        routes = [_make_route()]
        prompt = build_rerank_prompt(routes, SAMPLE_PERSONA, SAMPLE_ARCHETYPE, SAMPLE_CONTEXT)
        assert "route_index" in prompt
        assert "score" in prompt
        assert "justification" in prompt

    def test_system_prompt_is_nonempty(self) -> None:
        assert len(SYSTEM_PROMPT) > 100
        assert "Bogazici" in SYSTEM_PROMPT


# ---------------------------------------------------------------------------
# Response parsing
# ---------------------------------------------------------------------------


class TestParseResponse:
    def test_valid_json(self) -> None:
        raw = json.dumps(
            {
                "rankings": [
                    {"route_index": 1, "score": 0.9, "justification": "Best for anxious walker"},
                    {"route_index": 0, "score": 0.7, "justification": "Longer but scenic"},
                ]
            }
        )
        result = parse_rerank_response(raw, 2)
        assert len(result) == 2
        assert result[0].original_rank == 1
        assert result[0].new_rank == 0
        assert result[0].score == pytest.approx(0.9)
        assert result[1].original_rank == 0
        assert result[1].new_rank == 1

    def test_strips_markdown_fences(self) -> None:
        raw = (
            "```json\n"
            + json.dumps(
                {
                    "rankings": [
                        {"route_index": 0, "score": 0.8, "justification": "Good route"},
                    ]
                }
            )
            + "\n```"
        )
        result = parse_rerank_response(raw, 1)
        assert len(result) == 1
        assert result[0].score == pytest.approx(0.8)

    def test_invalid_json_raises(self) -> None:
        with pytest.raises(json.JSONDecodeError):
            parse_rerank_response("not json at all", 1)

    def test_missing_rankings_key_raises(self) -> None:
        raw = json.dumps({"results": []})
        with pytest.raises(KeyError):
            parse_rerank_response(raw, 1)

    def test_five_routes(self) -> None:
        rankings = [
            {"route_index": i, "score": 1.0 - i * 0.2, "justification": f"Route {i}"}
            for i in range(5)
        ]
        raw = json.dumps({"rankings": rankings})
        result = parse_rerank_response(raw, 5)
        assert len(result) == 5
        assert all(isinstance(r, RankedRoute) for r in result)
        # Verify new_rank assignment
        for i, r in enumerate(result):
            assert r.new_rank == i


# ---------------------------------------------------------------------------
# RouteReRanker configuration
# ---------------------------------------------------------------------------


class TestReRankerConfig:
    def test_default_model(self) -> None:
        reranker = RouteReRanker()
        assert reranker.model == "gpt-4o-mini"

    def test_temperature_zero_for_determinism(self) -> None:
        reranker = RouteReRanker()
        assert reranker.temperature == 0.0

    def test_empty_log_initially(self) -> None:
        reranker = RouteReRanker()
        assert reranker.call_log == []

    def test_custom_model(self) -> None:
        reranker = RouteReRanker(model="gpt-4o", temperature=0.3)
        assert reranker.model == "gpt-4o"
        assert reranker.temperature == 0.3
