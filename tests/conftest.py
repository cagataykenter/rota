"""Shared test fixtures: personas, routes, and test graphs."""

from __future__ import annotations

import networkx as nx
import pytest

from src.core.cost_function import RouteAttributes
from src.core.persona import PersonaProfile

# ---------------------------------------------------------------------------
# Persona fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def anxious_persona() -> PersonaProfile:
    """High N, high C, low O/SS -- prefers fast, safe, reliable routes."""
    return PersonaProfile(
        openness=0.2,
        conscientiousness=0.8,
        extraversion=0.3,
        agreeableness=0.5,
        neuroticism=0.9,
        sensation_seeking=0.2,
    )


@pytest.fixture()
def adventurous_persona() -> PersonaProfile:
    """High O, high E, high SS, low N -- prefers scenic, novel routes."""
    return PersonaProfile(
        openness=0.9,
        conscientiousness=0.3,
        extraversion=0.8,
        agreeableness=0.6,
        neuroticism=0.1,
        sensation_seeking=0.8,
    )


@pytest.fixture()
def balanced_persona() -> PersonaProfile:
    """All traits at 0.5 -- neutral baseline persona."""
    return PersonaProfile(
        openness=0.5,
        conscientiousness=0.5,
        extraversion=0.5,
        agreeableness=0.5,
        neuroticism=0.5,
        sensation_seeking=0.5,
    )


@pytest.fixture()
def conscientious_persona() -> PersonaProfile:
    """Very high C -- prefers reliable, time-efficient routes."""
    return PersonaProfile(
        openness=0.5,
        conscientiousness=0.95,
        extraversion=0.5,
        agreeableness=0.5,
        neuroticism=0.3,
        sensation_seeking=0.4,
    )


@pytest.fixture()
def agreeable_persona() -> PersonaProfile:
    """Very high A -- prefers eco-friendly, crowd-tolerant routes."""
    return PersonaProfile(
        openness=0.5,
        conscientiousness=0.5,
        extraversion=0.5,
        agreeableness=0.95,
        neuroticism=0.3,
        sensation_seeking=0.4,
    )


# ---------------------------------------------------------------------------
# Route attribute fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def fast_ugly_route() -> RouteAttributes:
    """Fast, reliable, well-lit but low scenic, crowded."""
    return RouteAttributes(
        travel_time=0.1,
        scenic_score=0.1,
        elevation_gain=0.1,
        reliability=0.9,
        carbon_emission=0.3,
        crowding_level=0.8,
        weather_exposure=0.2,
        safety_lighting=0.9,
    )


@pytest.fixture()
def slow_scenic_route() -> RouteAttributes:
    """Slow, very scenic, hilly, uncrowded."""
    return RouteAttributes(
        travel_time=0.8,
        scenic_score=0.95,
        elevation_gain=0.6,
        reliability=0.5,
        carbon_emission=0.1,
        crowding_level=0.2,
        weather_exposure=0.7,
        safety_lighting=0.6,
    )


@pytest.fixture()
def balanced_route() -> RouteAttributes:
    """Moderate across all attributes."""
    return RouteAttributes(
        travel_time=0.5,
        scenic_score=0.5,
        elevation_gain=0.3,
        reliability=0.95,
        carbon_emission=0.4,
        crowding_level=0.5,
        weather_exposure=0.5,
        safety_lighting=0.7,
    )


# ---------------------------------------------------------------------------
# Test graph fixture
# ---------------------------------------------------------------------------


@pytest.fixture()
def campus_test_graph() -> nx.MultiDiGraph:
    """Small campus graph with two distinct paths for persona routing tests.

    Layout:
        1 --- 2 --- 4
        |           |
        1 --- 3 --- 4

    Path 1->2->4: fast (flat road, not scenic, crowded, unlit)
    Path 1->3->4: scenic (footway with stairs, slow, uncrowded, well-lit)
    """
    G = nx.MultiDiGraph()

    G.add_node(1, x=29.050, y=41.080, elevation=10.0)
    G.add_node(2, x=29.052, y=41.080, elevation=12.0)
    G.add_node(3, x=29.051, y=41.079, elevation=50.0)
    G.add_node(4, x=29.053, y=41.080, elevation=15.0)

    # Fast route: 1->2->4
    G.add_edge(
        1,
        2,
        key=0,
        length=100.0,
        walk_time_s=80.0,
        grade=0.02,
        highway="residential",
        scenic_score=0.2,
        is_steps=False,
        crowding_level=0.5,
        weather_exposure=0.9,
        safety_lighting=0.5,
    )
    G.add_edge(
        2,
        4,
        key=0,
        length=100.0,
        walk_time_s=80.0,
        grade=0.03,
        highway="residential",
        scenic_score=0.2,
        is_steps=False,
        crowding_level=0.5,
        weather_exposure=0.9,
        safety_lighting=0.5,
    )

    # Scenic route: 1->3->4
    G.add_edge(
        1,
        3,
        key=0,
        length=150.0,
        walk_time_s=200.0,
        grade=0.27,
        highway="steps",
        scenic_score=0.9,
        is_steps=True,
        crowding_level=0.1,
        weather_exposure=0.9,
        safety_lighting=0.9,
    )
    G.add_edge(
        3,
        4,
        key=0,
        length=180.0,
        walk_time_s=250.0,
        grade=-0.19,
        highway="footway",
        scenic_score=0.8,
        is_steps=False,
        crowding_level=0.2,
        weather_exposure=0.9,
        safety_lighting=0.9,
    )

    # Reverse edges
    G.add_edge(
        2,
        1,
        key=0,
        length=100.0,
        walk_time_s=80.0,
        grade=-0.02,
        highway="residential",
        scenic_score=0.2,
        is_steps=False,
        crowding_level=0.5,
        weather_exposure=0.9,
        safety_lighting=0.5,
    )
    G.add_edge(
        4,
        2,
        key=0,
        length=100.0,
        walk_time_s=80.0,
        grade=-0.03,
        highway="residential",
        scenic_score=0.2,
        is_steps=False,
        crowding_level=0.5,
        weather_exposure=0.9,
        safety_lighting=0.5,
    )
    G.add_edge(
        3,
        1,
        key=0,
        length=150.0,
        walk_time_s=120.0,
        grade=-0.27,
        highway="steps",
        scenic_score=0.9,
        is_steps=True,
        crowding_level=0.1,
        weather_exposure=0.9,
        safety_lighting=0.9,
    )
    G.add_edge(
        4,
        3,
        key=0,
        length=180.0,
        walk_time_s=300.0,
        grade=0.19,
        highway="footway",
        scenic_score=0.8,
        is_steps=False,
        crowding_level=0.2,
        weather_exposure=0.9,
        safety_lighting=0.9,
    )

    G.graph["crs"] = "EPSG:4326"
    return G
