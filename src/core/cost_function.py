"""Persona-weighted route cost function.

Implements C(r, p) = Σ βₖ(p)·fₖ(r) using the MNL formulation where
βₖ = β₀ₖ + Σⱼ γₖⱼ · Ψⱼ.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from src.core.persona import (
    MobilityWeights,
    PersonaProfile,
    WeightConfig,
    derive_weights,
)


@dataclass(frozen=True, slots=True)
class RouteAttributes:
    """Normalized route attributes for cost computation.

    All values are in [0, 1]. Inversions applied in as_cost_vector().
    """

    travel_time: float  # T(r): normalized travel time
    scenic_score: float  # S(r): scenic quality (1 = very scenic)
    elevation_gain: float  # E(r): normalized elevation gain
    reliability: float  # R(r): schedule reliability (1 = very reliable)
    carbon_emission: float  # K(r): normalized carbon emission
    crowding_level: float  # W(r): crowding level (1 = very crowded)
    weather_exposure: float  # X(r): weather exposure (1 = fully exposed)
    safety_lighting: float  # L(r): lighting quality (1 = well-lit)

    def __post_init__(self) -> None:
        for field_name in self.__dataclass_fields__:
            value = getattr(self, field_name)
            if not 0.0 <= value <= 1.0:
                msg = f"{field_name} must be in [0, 1], got {value}"
                raise ValueError(msg)

    def as_cost_vector(self) -> np.ndarray:
        """Return the cost-transformed attribute vector.

        Inverted (high = good → low cost): scenic, reliability, lighting.
        Direct (high = bad → high cost): time, elevation, carbon, crowding, weather.
        Order matches MobilityWeights.as_array().
        """
        return np.array(
            [
                self.travel_time,
                1.0 - self.scenic_score,
                self.elevation_gain,
                1.0 - self.reliability,
                self.carbon_emission,
                self.crowding_level,
                self.weather_exposure,
                1.0 - self.safety_lighting,
            ]
        )


@dataclass(frozen=True, slots=True)
class CostBreakdown:
    """Detailed breakdown of route cost by component."""

    total: float
    time_cost: float
    scenic_cost: float
    elevation_cost: float
    reliability_cost: float
    carbon_cost: float
    crowding_cost: float
    weather_cost: float
    lighting_cost: float

    @property
    def components(self) -> dict[str, float]:
        return {
            "time": self.time_cost,
            "scenic": self.scenic_cost,
            "elevation": self.elevation_cost,
            "reliability": self.reliability_cost,
            "carbon": self.carbon_cost,
            "crowding": self.crowding_cost,
            "weather": self.weather_cost,
            "lighting": self.lighting_cost,
        }


def compute_route_cost(
    route: RouteAttributes,
    persona: PersonaProfile,
    *,
    weights: MobilityWeights | None = None,
    config: WeightConfig | None = None,
) -> CostBreakdown:
    """Compute the persona-weighted cost of a route.

    C(r, p) = w₁·T + w₂·(1-S) + w₃·E + w₄·(1-R) + w₅·K + w₆·W + w₇·X + w₈·(1-L)

    Args:
        route: Normalized route attributes.
        persona: Personality profile.
        weights: Pre-computed weights. If None, derived from persona.
        config: MNL config for weight derivation. Ignored if weights provided.
    """
    if weights is None:
        weights = derive_weights(persona, config=config)

    w = weights.as_array()
    f = route.as_cost_vector()
    components = w * f

    return CostBreakdown(
        total=float(components.sum()),
        time_cost=float(components[0]),
        scenic_cost=float(components[1]),
        elevation_cost=float(components[2]),
        reliability_cost=float(components[3]),
        carbon_cost=float(components[4]),
        crowding_cost=float(components[5]),
        weather_cost=float(components[6]),
        lighting_cost=float(components[7]),
    )


def compute_alignment_score(
    route: RouteAttributes,
    persona: PersonaProfile,
) -> float:
    """Compute how well a route aligns with a persona's preferences.

    Returns a score in [0, 1] where 1 = perfect alignment (cost = 0).
    """
    breakdown = compute_route_cost(route, persona)
    return 1.0 - breakdown.total


# ---------------------------------------------------------------------------
# Multi-modal route attributes
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class MultiModalRouteAttributes:
    """Extended route attributes for multi-modal trips.

    Includes the base 8 attributes plus mode-specific metrics.
    """

    # Base attributes (same as RouteAttributes)
    travel_time: float
    scenic_score: float
    elevation_gain: float
    reliability: float
    carbon_emission: float
    crowding_level: float
    weather_exposure: float
    safety_lighting: float

    # Multi-modal extensions
    monetary_cost: float  # normalized [0,1]
    wait_time: float  # normalized [0,1]
    transfer_count: int  # number of mode switches
    co2_total_g: float  # absolute grams CO2
    modes_used: tuple[str, ...]  # sequence of modes in trip

    def base_attributes(self) -> RouteAttributes:
        """Extract base RouteAttributes for compatibility."""
        return RouteAttributes(
            travel_time=self.travel_time,
            scenic_score=self.scenic_score,
            elevation_gain=self.elevation_gain,
            reliability=self.reliability,
            carbon_emission=self.carbon_emission,
            crowding_level=self.crowding_level,
            weather_exposure=self.weather_exposure,
            safety_lighting=self.safety_lighting,
        )


def rank_routes(
    routes: list[RouteAttributes],
    persona: PersonaProfile,
    *,
    config: WeightConfig | None = None,
) -> list[tuple[int, CostBreakdown]]:
    """Rank multiple routes by persona-weighted cost (ascending)."""
    weights = derive_weights(persona, config=config)
    costs = [
        (i, compute_route_cost(route, persona, weights=weights)) for i, route in enumerate(routes)
    ]
    costs.sort(key=lambda x: x[1].total)
    return costs


def normalize_attribute(
    value: float,
    min_val: float,
    max_val: float,
) -> float:
    """Min-max normalize a raw attribute value to [0, 1].

    Returns 0.0 if min == max.
    """
    if max_val == min_val:
        return 0.0
    return max(0.0, min(1.0, (value - min_val) / (max_val - min_val)))
