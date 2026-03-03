"""Unit tests for the route cost function."""

from __future__ import annotations

import pytest

from src.core.cost_function import (
    CostBreakdown,
    RouteAttributes,
    compute_alignment_score,
    compute_route_cost,
    normalize_attribute,
    rank_routes,
)
from src.core.persona import MobilityWeights, PersonaProfile, derive_weights


# --- Canonical test personas ---

ANXIOUS = PersonaProfile(
    openness=0.2, conscientiousness=0.8, extraversion=0.3,
    agreeableness=0.5, neuroticism=0.9, sensation_seeking=0.2,
)

ADVENTUROUS = PersonaProfile(
    openness=0.9, conscientiousness=0.3, extraversion=0.8,
    agreeableness=0.6, neuroticism=0.1, sensation_seeking=0.8,
)

BALANCED = PersonaProfile(
    openness=0.5, conscientiousness=0.5, extraversion=0.5,
    agreeableness=0.5, neuroticism=0.5, sensation_seeking=0.5,
)


# --- Test routes ---

FAST_UGLY_ROUTE = RouteAttributes(
    travel_time=0.1, scenic_score=0.1,
    elevation_gain=0.1, reliability=0.9, carbon_emission=0.3,
    crowding_level=0.8, weather_exposure=0.2, safety_lighting=0.9,
)

SLOW_SCENIC_ROUTE = RouteAttributes(
    travel_time=0.8, scenic_score=0.95,
    elevation_gain=0.6, reliability=0.5, carbon_emission=0.1,
    crowding_level=0.2, weather_exposure=0.7, safety_lighting=0.6,
)

RELIABLE_MODERATE_ROUTE = RouteAttributes(
    travel_time=0.5, scenic_score=0.5,
    elevation_gain=0.3, reliability=0.95, carbon_emission=0.4,
    crowding_level=0.5, weather_exposure=0.5, safety_lighting=0.7,
)

ECO_ROUTE = RouteAttributes(
    travel_time=0.6, scenic_score=0.6,
    elevation_gain=0.4, reliability=0.6, carbon_emission=0.05,
    crowding_level=0.4, weather_exposure=0.6, safety_lighting=0.5,
)


class TestRouteAttributes:
    def test_valid_creation(self) -> None:
        r = RouteAttributes(0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5)
        assert r.travel_time == 0.5

    def test_boundary_values(self) -> None:
        r = RouteAttributes(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        assert r.travel_time == 0.0

    def test_invalid_negative_raises(self) -> None:
        with pytest.raises(ValueError, match="must be in"):
            RouteAttributes(-0.1, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5)

    def test_invalid_above_one_raises(self) -> None:
        with pytest.raises(ValueError, match="must be in"):
            RouteAttributes(0.5, 1.1, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5)

    def test_cost_vector_inverts_scenic(self) -> None:
        r = RouteAttributes(0.5, 0.8, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5)
        vec = r.as_cost_vector()
        assert vec[1] == pytest.approx(0.2)  # 1 - 0.8

    def test_cost_vector_inverts_reliability(self) -> None:
        r = RouteAttributes(0.5, 0.5, 0.5, 0.9, 0.5, 0.5, 0.5, 0.5)
        vec = r.as_cost_vector()
        assert vec[3] == pytest.approx(0.1)  # 1 - 0.9

    def test_cost_vector_inverts_lighting(self) -> None:
        r = RouteAttributes(0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.9)
        vec = r.as_cost_vector()
        assert vec[7] == pytest.approx(0.1)  # 1 - 0.9

    def test_cost_vector_crowding_direct(self) -> None:
        r = RouteAttributes(0.5, 0.5, 0.5, 0.5, 0.5, 0.8, 0.5, 0.5)
        vec = r.as_cost_vector()
        assert vec[5] == pytest.approx(0.8)  # direct, not inverted

    def test_cost_vector_length(self) -> None:
        r = RouteAttributes(0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5)
        assert len(r.as_cost_vector()) == 8


class TestComputeRouteCost:
    def test_cost_is_non_negative(self) -> None:
        cost = compute_route_cost(FAST_UGLY_ROUTE, ANXIOUS)
        assert cost.total >= 0.0

    def test_cost_at_most_one(self) -> None:
        worst = RouteAttributes(1.0, 0.0, 1.0, 0.0, 1.0, 1.0, 1.0, 0.0)
        cost = compute_route_cost(worst, BALANCED)
        assert cost.total <= 1.0 + 1e-6

    def test_zero_cost_route(self) -> None:
        perfect = RouteAttributes(0.0, 1.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
        cost = compute_route_cost(perfect, BALANCED)
        assert abs(cost.total) < 1e-6

    def test_components_sum_to_total(self) -> None:
        cost = compute_route_cost(FAST_UGLY_ROUTE, ANXIOUS)
        component_sum = sum(cost.components.values())
        assert component_sum == pytest.approx(cost.total, abs=1e-6)

    def test_anxious_prefers_fast_route(self) -> None:
        fast_cost = compute_route_cost(FAST_UGLY_ROUTE, ANXIOUS)
        slow_cost = compute_route_cost(SLOW_SCENIC_ROUTE, ANXIOUS)
        assert fast_cost.total < slow_cost.total

    def test_adventurous_prefers_scenic_route(self) -> None:
        fast_cost_adv = compute_route_cost(FAST_UGLY_ROUTE, ADVENTUROUS)
        slow_cost_adv = compute_route_cost(SLOW_SCENIC_ROUTE, ADVENTUROUS)
        fast_cost_anx = compute_route_cost(FAST_UGLY_ROUTE, ANXIOUS)
        slow_cost_anx = compute_route_cost(SLOW_SCENIC_ROUTE, ANXIOUS)
        adv_ratio = slow_cost_adv.total / max(fast_cost_adv.total, 1e-10)
        anx_ratio = slow_cost_anx.total / max(fast_cost_anx.total, 1e-10)
        assert adv_ratio < anx_ratio

    def test_custom_weights_override(self) -> None:
        w = MobilityWeights(1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        cost = compute_route_cost(FAST_UGLY_ROUTE, BALANCED, weights=w)
        assert cost.total == pytest.approx(FAST_UGLY_ROUTE.travel_time)

    def test_different_personas_produce_different_costs(self) -> None:
        cost1 = compute_route_cost(FAST_UGLY_ROUTE, ANXIOUS)
        cost2 = compute_route_cost(FAST_UGLY_ROUTE, ADVENTUROUS)
        assert cost1.total != pytest.approx(cost2.total, abs=0.01)

    def test_eight_components_in_breakdown(self) -> None:
        cost = compute_route_cost(FAST_UGLY_ROUTE, BALANCED)
        assert len(cost.components) == 8


class TestAlignmentScore:
    def test_alignment_in_range(self) -> None:
        score = compute_alignment_score(FAST_UGLY_ROUTE, ANXIOUS)
        assert 0.0 <= score <= 1.0

    def test_perfect_route_alignment(self) -> None:
        perfect = RouteAttributes(0.0, 1.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
        score = compute_alignment_score(perfect, BALANCED)
        assert score == pytest.approx(1.0, abs=1e-6)

    def test_higher_alignment_for_matching_persona(self) -> None:
        fast_align = compute_alignment_score(FAST_UGLY_ROUTE, ANXIOUS)
        slow_align = compute_alignment_score(SLOW_SCENIC_ROUTE, ANXIOUS)
        assert fast_align > slow_align


class TestRankRoutes:
    def test_ranking_order(self) -> None:
        routes = [FAST_UGLY_ROUTE, SLOW_SCENIC_ROUTE, RELIABLE_MODERATE_ROUTE, ECO_ROUTE]
        ranked = rank_routes(routes, BALANCED)
        costs = [c.total for _, c in ranked]
        assert costs == sorted(costs)

    def test_ranking_preserves_indices(self) -> None:
        routes = [FAST_UGLY_ROUTE, SLOW_SCENIC_ROUTE]
        ranked = rank_routes(routes, BALANCED)
        indices = {idx for idx, _ in ranked}
        assert indices == {0, 1}

    def test_ranking_returns_all_routes(self) -> None:
        routes = [FAST_UGLY_ROUTE, SLOW_SCENIC_ROUTE, ECO_ROUTE]
        ranked = rank_routes(routes, BALANCED)
        assert len(ranked) == 3

    def test_anxious_ranks_fast_first(self) -> None:
        routes = [SLOW_SCENIC_ROUTE, FAST_UGLY_ROUTE]
        ranked = rank_routes(routes, ANXIOUS)
        assert ranked[0][0] == 1  # fast route at index 1


class TestNormalizeAttribute:
    def test_min_value(self) -> None:
        assert normalize_attribute(0, 0, 100) == 0.0

    def test_max_value(self) -> None:
        assert normalize_attribute(100, 0, 100) == 1.0

    def test_mid_value(self) -> None:
        assert normalize_attribute(50, 0, 100) == pytest.approx(0.5)

    def test_equal_min_max(self) -> None:
        assert normalize_attribute(5, 5, 5) == 0.0

    def test_clips_below_min(self) -> None:
        assert normalize_attribute(-10, 0, 100) == 0.0

    def test_clips_above_max(self) -> None:
        assert normalize_attribute(150, 0, 100) == 1.0
