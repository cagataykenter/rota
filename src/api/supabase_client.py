"""Supabase client for field study data persistence.

Thin wrapper around supabase-py. Uses service_role key (no RLS)
since participants authenticate via pre-generated codes.
"""

from __future__ import annotations

import os
from functools import lru_cache

from supabase import Client, create_client


@lru_cache(maxsize=1)
def get_client() -> Client:
    """Return cached Supabase client singleton."""
    url = os.environ["SUPABASE_URL"]
    key = os.environ["SUPABASE_SERVICE_KEY"]
    return create_client(url, key)


# ---------------------------------------------------------------------------
# Participant CRUD
# ---------------------------------------------------------------------------


def lookup_participant(code: str) -> dict | None:
    """Find participant by their 6-char code. Returns row dict or None."""
    resp = (
        get_client()
        .table("participants")
        .select("*")
        .eq("participant_code", code.upper())
        .maybe_single()
        .execute()
    )
    return resp.data


def update_participant_persona(
    participant_id: str,
    *,
    openness: float,
    conscientiousness: float,
    extraversion: float,
    agreeableness: float,
    neuroticism: float,
    sensation_seeking: float,
    archetype_name: str,
    archetype_confidence: float,
) -> None:
    """Save persona traits and archetype after survey completion."""
    get_client().table("participants").update({
        "openness": openness,
        "conscientiousness": conscientiousness,
        "extraversion": extraversion,
        "agreeableness": agreeableness,
        "neuroticism": neuroticism,
        "sensation_seeking": sensation_seeking,
        "archetype_name": archetype_name,
        "archetype_confidence": archetype_confidence,
        "survey_complete": True,
    }).eq("id", participant_id).execute()


def update_participant_gps_consent(
    participant_id: str, *, consent: bool
) -> None:
    """Update GPS consent status."""
    get_client().table("participants").update({
        "gps_consent": consent,
    }).eq("id", participant_id).execute()


def mark_post_survey_complete(participant_id: str) -> None:
    """Mark participant as having completed the post-study survey."""
    get_client().table("participants").update({
        "post_survey_complete": True,
    }).eq("id", participant_id).execute()


# ---------------------------------------------------------------------------
# Survey responses
# ---------------------------------------------------------------------------


def save_survey_response(
    participant_id: str,
    *,
    tipi_responses: list[int],
    mobility_responses: list[int],
    ocean_scores: dict,
    mobility_scores: dict,
    completion_time_s: float,
) -> str:
    """Insert survey response. Returns the new row ID."""
    resp = get_client().table("field_survey_responses").insert({
        "participant_id": participant_id,
        "tipi_responses": tipi_responses,
        "mobility_responses": mobility_responses,
        "ocean_scores": ocean_scores,
        "mobility_scores": mobility_scores,
        "completion_time_s": completion_time_s,
    }).execute()
    return resp.data[0]["id"]


# ---------------------------------------------------------------------------
# Route choices
# ---------------------------------------------------------------------------


def save_route_choice(
    participant_id: str,
    *,
    origin_node: int,
    origin_name: str,
    destination_node: int,
    destination_name: str,
    route_rank: int,
    route_name: str,
    path_nodes: list[int],
    total_length_m: float,
    total_walk_time_s: float,
    total_elevation_gain_m: float,
    steps_count: int,
    persona_cost: float,
    alignment_score: float,
    routing_mode: str,
) -> str:
    """Insert route choice. Returns the new row ID."""
    resp = get_client().table("field_route_choices").insert({
        "participant_id": participant_id,
        "origin_node": origin_node,
        "origin_name": origin_name,
        "destination_node": destination_node,
        "destination_name": destination_name,
        "route_rank": route_rank,
        "route_name": route_name,
        "path_nodes": path_nodes,
        "total_length_m": total_length_m,
        "total_walk_time_s": total_walk_time_s,
        "total_elevation_gain_m": total_elevation_gain_m,
        "steps_count": steps_count,
        "persona_cost": persona_cost,
        "alignment_score": alignment_score,
        "routing_mode": routing_mode,
    }).execute()
    return resp.data[0]["id"]


# ---------------------------------------------------------------------------
# GPS traces
# ---------------------------------------------------------------------------


def save_gps_trace(
    participant_id: str,
    *,
    route_choice_id: str | None = None,
    cloaked_points: list[dict],
    total_distance_m: float | None = None,
    duration_s: float | None = None,
    avg_speed_ms: float | None = None,
    max_speed_ms: float | None = None,
    n_stops: int | None = None,
    straightness_ratio: float | None = None,
    deviation_score: float | None = None,
    raw_point_count: int | None = None,
    cleaned_point_count: int | None = None,
) -> str:
    """Insert cloaked GPS trace. Returns the new row ID."""
    row: dict = {
        "participant_id": participant_id,
        "cloaked_points": cloaked_points,
    }
    if route_choice_id:
        row["route_choice_id"] = route_choice_id
    for field in (
        "total_distance_m", "duration_s", "avg_speed_ms", "max_speed_ms",
        "n_stops", "straightness_ratio", "deviation_score",
        "raw_point_count", "cleaned_point_count",
    ):
        val = locals()[field]
        if val is not None:
            row[field] = val

    resp = get_client().table("gps_traces").insert(row).execute()
    return resp.data[0]["id"]


# ---------------------------------------------------------------------------
# Post-study survey
# ---------------------------------------------------------------------------


def save_post_survey(
    participant_id: str,
    *,
    sus_responses: list[int],
    sus_score: float,
    custom_responses: list[int],
    custom_mean: float,
    nps_score: int,
    open_text: str,
) -> str:
    """Insert post-study survey. Returns the new row ID."""
    resp = get_client().table("field_post_surveys").insert({
        "participant_id": participant_id,
        "sus_responses": sus_responses,
        "sus_score": sus_score,
        "custom_responses": custom_responses,
        "custom_mean": custom_mean,
        "nps_score": nps_score,
        "open_text": open_text,
    }).execute()
    return resp.data[0]["id"]


# ---------------------------------------------------------------------------
# Session events
# ---------------------------------------------------------------------------


def log_session_event(
    participant_id: str,
    session_id: str,
    event_type: str,
    page: str = "",
    metadata: dict | None = None,
) -> None:
    """Log a session event to Supabase."""
    get_client().table("session_events").insert({
        "participant_id": participant_id,
        "session_id": session_id,
        "event_type": event_type,
        "page": page,
        "metadata": metadata or {},
    }).execute()


# ---------------------------------------------------------------------------
# Admin queries
# ---------------------------------------------------------------------------


def get_all_participants() -> list[dict]:
    """Return all participants for admin dashboard."""
    resp = (
        get_client()
        .table("participants")
        .select("*")
        .order("created_at")
        .execute()
    )
    return resp.data


def get_engagement_summary() -> dict:
    """Return aggregate engagement metrics."""
    participants = get_all_participants()
    total = len(participants)
    survey_done = sum(1 for p in participants if p.get("survey_complete"))
    post_done = sum(1 for p in participants if p.get("post_survey_complete"))
    gps_consent = sum(1 for p in participants if p.get("gps_consent"))

    events_resp = (
        get_client()
        .table("session_events")
        .select("id", count="exact")
        .execute()
    )
    routes_resp = (
        get_client()
        .table("field_route_choices")
        .select("id", count="exact")
        .execute()
    )
    gps_resp = (
        get_client()
        .table("gps_traces")
        .select("id", count="exact")
        .execute()
    )

    return {
        "total_participants": total,
        "surveys_completed": survey_done,
        "post_surveys_completed": post_done,
        "gps_consented": gps_consent,
        "total_events": events_resp.count or 0,
        "total_route_choices": routes_resp.count or 0,
        "total_gps_traces": gps_resp.count or 0,
    }
