"""Supabase client — thin wrapper with error handling and logging."""

from __future__ import annotations

import logging
import os
from functools import lru_cache

from supabase import Client, create_client

logger = logging.getLogger(__name__)

_SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
_SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "")
_db_available: bool = bool(_SUPABASE_URL and _SUPABASE_KEY)

if not _db_available:
    logger.error("SUPABASE_URL or SUPABASE_SERVICE_KEY not set")

_ZERO_ENGAGEMENT: dict = {
    "total_participants": 0,
    "surveys_completed": 0,
    "post_surveys_completed": 0,
    "gps_consented": 0,
    "total_events": 0,
    "total_route_choices": 0,
    "total_gps_traces": 0,
}


@lru_cache(maxsize=1)
def get_client() -> Client:
    """Return cached Supabase client singleton."""
    return create_client(_SUPABASE_URL, _SUPABASE_KEY)


def check_connection() -> bool:
    """Verify Supabase is reachable by running a lightweight query."""
    if not _db_available:
        return False
    try:
        get_client().table("participants").select("id").limit(1).execute()
        return True
    except Exception as e:
        logger.warning(f"Supabase error in check_connection: {e}")
        return False


def _safe_insert(table: str, row: dict, caller: str) -> str | None:
    if not _db_available:
        return None
    try:
        resp = get_client().table(table).insert(row).execute()
        return resp.data[0]["id"]
    except Exception as e:
        logger.warning(f"Supabase error in {caller}: {e}")
        return None


def _safe_update(table: str, data: dict, eq_col: str, eq_val: str, caller: str) -> bool:
    if not _db_available:
        return False
    try:
        get_client().table(table).update(data).eq(eq_col, eq_val).execute()
        return True
    except Exception as e:
        logger.warning(f"Supabase error in {caller}: {e}")
        return False


def lookup_participant(code: str) -> dict | None:
    """Find participant by their 6-char code. Returns row dict or None."""
    if not _db_available:
        return None
    try:
        resp = (
            get_client()
            .table("participants")
            .select("*")
            .eq("participant_code", code.upper())
            .maybe_single()
            .execute()
        )
        return resp.data
    except Exception as e:
        logger.warning(f"Supabase error in lookup_participant: {e}")
        return None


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
) -> bool:
    """Save persona traits and archetype after survey completion."""
    return _safe_update(
        "participants",
        {
            "openness": openness,
            "conscientiousness": conscientiousness,
            "extraversion": extraversion,
            "agreeableness": agreeableness,
            "neuroticism": neuroticism,
            "sensation_seeking": sensation_seeking,
            "archetype_name": archetype_name,
            "archetype_confidence": archetype_confidence,
            "survey_complete": True,
        },
        "id",
        participant_id,
        "update_participant_persona",
    )


def update_participant_gps_consent(participant_id: str, *, consent: bool) -> bool:
    """Update GPS consent status."""
    return _safe_update(
        "participants",
        {"gps_consent": consent},
        "id",
        participant_id,
        "update_participant_gps_consent",
    )


def mark_post_survey_complete(participant_id: str) -> bool:
    """Mark participant as having completed the post-study survey."""
    return _safe_update(
        "participants",
        {"post_survey_complete": True},
        "id",
        participant_id,
        "mark_post_survey_complete",
    )


def save_survey_response(
    participant_id: str,
    *,
    tipi_responses: list[int],
    mobility_responses: list[int],
    ocean_scores: dict,
    mobility_scores: dict,
    completion_time_s: float,
) -> str | None:
    """Insert survey response. Returns the new row ID or None."""
    return _safe_insert(
        "field_survey_responses",
        {
            "participant_id": participant_id,
            "tipi_responses": tipi_responses,
            "mobility_responses": mobility_responses,
            "ocean_scores": ocean_scores,
            "mobility_scores": mobility_scores,
            "completion_time_s": completion_time_s,
        },
        "save_survey_response",
    )


def save_bfi2xs_response(
    participant_id: str,
    *,
    bfi2xs_responses: list[int],
    mobility_responses: list[int],
    ocean_scores: dict,
    completion_time_s: float,
) -> str | None:
    """Insert BFI-2-XS survey response. Returns the new row ID or None."""
    return _safe_insert(
        "field_survey_responses",
        {
            "participant_id": participant_id,
            "bfi2xs_responses": bfi2xs_responses,
            "bfi2xs_mobility_responses": mobility_responses,
            "bfi2xs_ocean_scores": ocean_scores,
            "completion_time_s": completion_time_s,
            "survey_instrument": "bfi2xs",
        },
        "save_bfi2xs_response",
    )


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
    ab_condition: str,
    transport_mode: str,
) -> str | None:
    """Insert route choice. Returns the new row ID or None.

    ab_condition: 'persona' or 'control' — which routing engine produced this.
    transport_mode: 'walk_only' or 'multimodal' — what the user picked in the UI.
    """
    return _safe_insert(
        "field_route_choices",
        {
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
            "ab_condition": ab_condition,
            "transport_mode": transport_mode,
        },
        "save_route_choice",
    )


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
) -> str | None:
    """Insert cloaked GPS trace. Returns the new row ID or None."""
    if not _db_available:
        return None
    try:
        row: dict = {"participant_id": participant_id, "cloaked_points": cloaked_points}
        if route_choice_id:
            row["route_choice_id"] = route_choice_id
        optional = {
            "total_distance_m": total_distance_m,
            "duration_s": duration_s,
            "avg_speed_ms": avg_speed_ms,
            "max_speed_ms": max_speed_ms,
            "n_stops": n_stops,
            "straightness_ratio": straightness_ratio,
            "deviation_score": deviation_score,
            "raw_point_count": raw_point_count,
            "cleaned_point_count": cleaned_point_count,
        }
        row.update({k: v for k, v in optional.items() if v is not None})
        resp = get_client().table("gps_traces").insert(row).execute()
        return resp.data[0]["id"]
    except Exception as e:
        logger.warning(f"Supabase error in save_gps_trace: {e}")
        return None


def save_post_survey(
    participant_id: str,
    *,
    sus_responses: list[int],
    sus_score: float,
    custom_responses: list[int],
    custom_mean: float,
    nps_score: int,
    open_text: str,
) -> str | None:
    """Insert post-study survey. Returns the new row ID or None."""
    return _safe_insert(
        "field_post_surveys",
        {
            "participant_id": participant_id,
            "sus_responses": sus_responses,
            "sus_score": sus_score,
            "custom_responses": custom_responses,
            "custom_mean": custom_mean,
            "nps_score": nps_score,
            "open_text": open_text,
        },
        "save_post_survey",
    )


def delete_participant_data(participant_id: str) -> bool:
    """Soft-delete: mark participant data as deleted via deleted_at timestamp."""
    if not _db_available:
        return False
    try:
        from datetime import UTC, datetime

        now = datetime.now(UTC).isoformat()
        get_client().table("participants").update({"deleted_at": now}).eq(
            "id", participant_id
        ).execute()
        return True
    except Exception as e:
        logger.warning(f"Supabase error in delete_participant_data: {e}")
        return False


def log_session_event(
    participant_id: str,
    session_id: str,
    event_type: str,
    page: str = "",
    metadata: dict | None = None,
) -> bool:
    """Log a session event to Supabase."""
    if not _db_available:
        return False
    try:
        get_client().table("session_events").insert(
            {
                "participant_id": participant_id,
                "session_id": session_id,
                "event_type": event_type,
                "page": page,
                "metadata": metadata or {},
            }
        ).execute()
        return True
    except Exception as e:
        logger.warning(f"Supabase error in log_session_event: {e}")
        return False


def get_all_participants() -> list[dict]:
    """Return all participants for admin dashboard."""
    if not _db_available:
        return []
    try:
        resp = get_client().table("participants").select("*").order("created_at").execute()
        return resp.data
    except Exception as e:
        logger.warning(f"Supabase error in get_all_participants: {e}")
        return []


def get_engagement_summary() -> dict:
    """Return aggregate engagement metrics."""
    if not _db_available:
        return dict(_ZERO_ENGAGEMENT)
    try:
        participants = get_all_participants()
        total = len(participants)
        survey_done = sum(1 for p in participants if p.get("survey_complete"))
        post_done = sum(1 for p in participants if p.get("post_survey_complete"))
        gps_consent = sum(1 for p in participants if p.get("gps_consent"))
        counts = {}
        for tbl, key in (
            ("session_events", "total_events"),
            ("field_route_choices", "total_route_choices"),
            ("gps_traces", "total_gps_traces"),
        ):
            r = get_client().table(tbl).select("id", count="exact").execute()
            counts[key] = r.count or 0
        return {
            "total_participants": total,
            "surveys_completed": survey_done,
            "post_surveys_completed": post_done,
            "gps_consented": gps_consent,
            **counts,
        }
    except Exception as e:
        logger.warning(f"Supabase error in get_engagement_summary: {e}")
        return dict(_ZERO_ENGAGEMENT)
