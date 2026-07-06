"""Property-based tests for cost function and persona model.

Uses Hypothesis to verify invariants that must hold for ALL inputs.
"""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from src.core.cost_function import (
    RouteAttributes,
    compute_alignment_score,
    compute_route_cost,
    normalize_attribute,
)
from src.core.persona import PersonaProfile, derive_weights

# --- Strategies ---

unit_float = st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False)

persona_strategy = st.builds(
    PersonaProfile,
    openness=unit_float,
    conscientiousness=unit_float,
    extraversion=unit_float,
    agreeableness=unit_float,
    neuroticism=unit_float,
    sensation_seeking=unit_float,
)

route_strategy = st.builds(
    RouteAttributes,
    travel_time=unit_float,
    scenic_score=unit_float,
    elevation_gain=unit_float,
    reliability=unit_float,
    carbon_emission=unit_float,
    crowding_level=unit_float,
    weather_exposure=unit_float,
    safety_lighting=unit_float,
)


# --- Weight invariants ---


class TestWeightProperties:
    @given(persona=persona_strategy)
    @settings(max_examples=200)
    def test_weights_always_sum_to_one(self, persona: PersonaProfile) -> None:
        weights = derive_weights(persona)
        total = sum(weights.as_array())
        assert abs(total - 1.0) < 1e-6

    @given(persona=persona_strategy)
    @settings(max_examples=200)
    def test_weights_always_positive(self, persona: PersonaProfile) -> None:
        weights = derive_weights(persona)
        assert all(w > 0 for w in weights.as_array())

    @given(persona=persona_strategy)
    @settings(max_examples=200)
    def test_weights_always_less_than_one(self, persona: PersonaProfile) -> None:
        weights = derive_weights(persona)
        assert all(w < 1.0 for w in weights.as_array())


# --- Cost function invariants ---


class TestCostProperties:
    @given(route=route_strategy, persona=persona_strategy)
    @settings(max_examples=200)
    def test_cost_always_non_negative(
        self, route: RouteAttributes, persona: PersonaProfile
    ) -> None:
        cost = compute_route_cost(route, persona)
        assert cost.total >= -1e-10  # small tolerance for floating point

    @given(route=route_strategy, persona=persona_strategy)
    @settings(max_examples=200)
    def test_cost_at_most_one(self, route: RouteAttributes, persona: PersonaProfile) -> None:
        cost = compute_route_cost(route, persona)
        assert cost.total <= 1.0 + 1e-6

    @given(route=route_strategy, persona=persona_strategy)
    @settings(max_examples=200)
    def test_components_sum_to_total(self, route: RouteAttributes, persona: PersonaProfile) -> None:
        cost = compute_route_cost(route, persona)
        component_sum = sum(cost.components.values())
        assert abs(component_sum - cost.total) < 1e-6

    @given(persona=persona_strategy)
    @settings(max_examples=100)
    def test_perfect_route_has_zero_cost(self, persona: PersonaProfile) -> None:
        perfect = RouteAttributes(0.0, 1.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
        cost = compute_route_cost(perfect, persona)
        assert abs(cost.total) < 1e-6

    @given(persona=persona_strategy)
    @settings(max_examples=100)
    def test_worst_route_has_max_cost(self, persona: PersonaProfile) -> None:
        worst = RouteAttributes(1.0, 0.0, 1.0, 0.0, 1.0, 1.0, 1.0, 0.0)
        cost = compute_route_cost(worst, persona)
        assert abs(cost.total - 1.0) < 1e-6


# --- Alignment score invariants ---


class TestAlignmentProperties:
    @given(route=route_strategy, persona=persona_strategy)
    @settings(max_examples=200)
    def test_alignment_in_unit_range(self, route: RouteAttributes, persona: PersonaProfile) -> None:
        score = compute_alignment_score(route, persona)
        assert -1e-10 <= score <= 1.0 + 1e-10


# --- Normalization invariants ---


class TestNormalizeProperties:
    @given(
        value=st.floats(min_value=-1000, max_value=1000, allow_nan=False, allow_infinity=False),
        min_val=st.floats(min_value=-500, max_value=0, allow_nan=False, allow_infinity=False),
        max_val=st.floats(min_value=0.01, max_value=500, allow_nan=False, allow_infinity=False),
    )
    @settings(max_examples=200)
    def test_normalize_always_in_unit_range(
        self, value: float, min_val: float, max_val: float
    ) -> None:
        if min_val >= max_val:
            return  # skip degenerate cases
        result = normalize_attribute(value, min_val, max_val)
        assert 0.0 <= result <= 1.0
