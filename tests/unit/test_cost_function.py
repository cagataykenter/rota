"""Unit tests for the route cost function."""

from __future__ import annotations

import pytest

from src.core.cost_function import (
    RouteAttributes,
    compute_alignment_score,
    compute_route_cost,
    normalize_attribute,
    rank_routes,
)
from src.core.persona import MobilityWeights

# --- Test-local routes (not shared across files) ---

ECO_ROUTE = RouteAttributes(
    travel_time=0.6,
    scenic_score=0.6,
    elevation_gain=0.4,
    reliability=0.6,
    carbon_emission=0.05,
    crowding_level=0.4,
    weather_exposure=0.6,
    safety_lighting=0.5,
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
    def test_cost_is_non_negative(self, fast_ugly_route, anxious_persona) -> None:
        cost = compute_route_cost(fast_ugly_route, anxious_persona)
        assert cost.total >= 0.0

    def test_cost_at_most_one(self, balanced_persona) -> None:
        worst = RouteAttributes(1.0, 0.0, 1.0, 0.0, 1.0, 1.0, 1.0, 0.0)
        cost = compute_route_cost(worst, balanced_persona)
        assert cost.total <= 1.0 + 1e-6

    def test_zero_cost_route(self, balanced_persona) -> None:
        perfect = RouteAttributes(0.0, 1.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
        cost = compute_route_cost(perfect, balanced_persona)
        assert abs(cost.total) < 1e-6

    def test_components_sum_to_total(self, fast_ugly_route, anxious_persona) -> None:
        cost = compute_route_cost(fast_ugly_route, anxious_persona)
        component_sum = sum(cost.components.values())
        assert component_sum == pytest.approx(cost.total, abs=1e-6)

    def test_anxious_prefers_fast_route(
        self,
        fast_ugly_route,
        slow_scenic_route,
        anxious_persona,
    ) -> None:
        fast_cost = compute_route_cost(fast_ugly_route, anxious_persona)
        slow_cost = compute_route_cost(slow_scenic_route, anxious_persona)
        assert fast_cost.total < slow_cost.total

    def test_adventurous_prefers_scenic_route(
        self,
        fast_ugly_route,
        slow_scenic_route,
        anxious_persona,
        adventurous_persona,
    ) -> None:
        fast_cost_adv = compute_route_cost(fast_ugly_route, adventurous_persona)
        slow_cost_adv = compute_route_cost(slow_scenic_route, adventurous_persona)
        fast_cost_anx = compute_route_cost(fast_ugly_route, anxious_persona)
        slow_cost_anx = compute_route_cost(slow_scenic_route, anxious_persona)
        adv_ratio = slow_cost_adv.total / max(fast_cost_adv.total, 1e-10)
        anx_ratio = slow_cost_anx.total / max(fast_cost_anx.total, 1e-10)
        assert adv_ratio < anx_ratio

    def test_custom_weights_override(self, fast_ugly_route, balanced_persona) -> None:
        w = MobilityWeights(1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        cost = compute_route_cost(fast_ugly_route, balanced_persona, weights=w)
        assert cost.total == pytest.approx(fast_ugly_route.travel_time)

    def test_different_personas_produce_different_costs(
        self,
        fast_ugly_route,
        anxious_persona,
        adventurous_persona,
    ) -> None:
        cost1 = compute_route_cost(fast_ugly_route, anxious_persona)
        cost2 = compute_route_cost(fast_ugly_route, adventurous_persona)
        assert cost1.total != pytest.approx(cost2.total, abs=0.01)

    def test_eight_components_in_breakdown(self, fast_ugly_route, balanced_persona) -> None:
        cost = compute_route_cost(fast_ugly_route, balanced_persona)
        assert len(cost.components) == 8


class TestAlignmentScore:
    def test_alignment_in_range(self, fast_ugly_route, anxious_persona) -> None:
        score = compute_alignment_score(fast_ugly_route, anxious_persona)
        assert 0.0 <= score <= 1.0

    def test_perfect_route_alignment(self, balanced_persona) -> None:
        perfect = RouteAttributes(0.0, 1.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
        score = compute_alignment_score(perfect, balanced_persona)
        assert score == pytest.approx(1.0, abs=1e-6)

    def test_higher_alignment_for_matching_persona(
        self,
        fast_ugly_route,
        slow_scenic_route,
        anxious_persona,
    ) -> None:
        fast_align = compute_alignment_score(fast_ugly_route, anxious_persona)
        slow_align = compute_alignment_score(slow_scenic_route, anxious_persona)
        assert fast_align > slow_align


class TestRankRoutes:
    def test_ranking_order(
        self,
        fast_ugly_route,
        slow_scenic_route,
        balanced_route,
        balanced_persona,
    ) -> None:
        routes = [fast_ugly_route, slow_scenic_route, balanced_route, ECO_ROUTE]
        ranked = rank_routes(routes, balanced_persona)
        costs = [c.total for _, c in ranked]
        assert costs == sorted(costs)

    def test_ranking_preserves_indices(
        self,
        fast_ugly_route,
        slow_scenic_route,
        balanced_persona,
    ) -> None:
        routes = [fast_ugly_route, slow_scenic_route]
        ranked = rank_routes(routes, balanced_persona)
        indices = {idx for idx, _ in ranked}
        assert indices == {0, 1}

    def test_ranking_returns_all_routes(
        self,
        fast_ugly_route,
        slow_scenic_route,
        balanced_persona,
    ) -> None:
        routes = [fast_ugly_route, slow_scenic_route, ECO_ROUTE]
        ranked = rank_routes(routes, balanced_persona)
        assert len(ranked) == 3

    def test_anxious_ranks_fast_first(
        self,
        slow_scenic_route,
        fast_ugly_route,
        anxious_persona,
    ) -> None:
        routes = [slow_scenic_route, fast_ugly_route]
        ranked = rank_routes(routes, anxious_persona)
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
