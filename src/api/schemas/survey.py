"""Pydantic schemas for survey and persona endpoints."""

from __future__ import annotations

from pydantic import BaseModel, Field


class SurveyRequest(BaseModel):
    """Raw survey submission (15 items, 7-point Likert)."""

    responses: list[int] = Field(
        ...,
        min_length=15,
        max_length=15,
        description="15 Likert responses (1-7): items 1-10 TIPI-TR, 11-15 mobility",
    )


class PersonaResponse(BaseModel):
    """Persona profile computed from survey."""

    openness: float
    conscientiousness: float
    extraversion: float
    agreeableness: float
    neuroticism: float
    sensation_seeking: float

    archetype_name: str
    archetype_name_tr: str
    archetype_confidence: float

    weights: dict[str, float]
    mobility_scores: dict[str, float]


class RouteRequest(BaseModel):
    """Route suggestion request."""

    origin_node: int
    destination_node: int
    k: int = Field(default=3, ge=1, le=10)

    # Persona (inline or from profile)
    openness: float = Field(default=0.5, ge=0.0, le=1.0)
    conscientiousness: float = Field(default=0.5, ge=0.0, le=1.0)
    extraversion: float = Field(default=0.5, ge=0.0, le=1.0)
    agreeableness: float = Field(default=0.5, ge=0.0, le=1.0)
    neuroticism: float = Field(default=0.5, ge=0.0, le=1.0)
    sensation_seeking: float = Field(default=0.5, ge=0.0, le=1.0)


class RouteSuggestion(BaseModel):
    """A single route suggestion."""

    rank: int
    path: list[int]
    total_length_m: float
    total_walk_time_s: float
    total_elevation_gain_m: float
    scenic_score: float
    steps_count: int
    persona_cost: float


class RouteResponse(BaseModel):
    """Response with top-K route suggestions."""

    routes: list[RouteSuggestion]
    persona_type: str


class BuildingInfo(BaseModel):
    """Campus building information."""

    node_id: int
    name: str
    lat: float
    lon: float
    zone_type: str


class GraphStats(BaseModel):
    """Campus graph statistics."""

    node_count: int
    edge_count: int
    total_length_km: float
    stairway_count: int
