"""Supabase admin query functions for the admin dashboard."""

from __future__ import annotations

import logging

from src.api.supabase_client import _db_available, get_client

logger = logging.getLogger(__name__)


def _safe_select(table: str, columns: str, caller: str) -> list[dict]:
    """Run a SELECT and return rows, or [] on failure."""
    if not _db_available:
        return []
    try:
        resp = get_client().table(table).select(columns).execute()
        return resp.data or []
    except Exception as e:
        logger.warning(f"Supabase error in {caller}: {e}")
        return []


def get_admin_overview() -> dict:
    """Aggregate counts and rates for the overview page."""
    participants = _safe_select(
        "participants",
        "id,ab_group,survey_complete,post_survey_complete,gps_consent,archetype_name",
        "get_admin_overview",
    )
    total = len(participants)
    if total == 0:
        return {
            "total": 0,
            "survey_done": 0,
            "survey_rate": 0.0,
            "post_done": 0,
            "persona_count": 0,
            "control_count": 0,
            "gps_consented": 0,
            "archetypes": {},
        }
    survey_done = sum(1 for p in participants if p.get("survey_complete"))
    post_done = sum(1 for p in participants if p.get("post_survey_complete"))
    persona_n = sum(1 for p in participants if p.get("ab_group") == "persona")
    control_n = total - persona_n
    gps_n = sum(1 for p in participants if p.get("gps_consent"))

    arch_counts: dict[str, int] = {}
    for p in participants:
        name = p.get("archetype_name")
        if name:
            arch_counts[name] = arch_counts.get(name, 0) + 1

    return {
        "total": total,
        "survey_done": survey_done,
        "survey_rate": survey_done / total if total else 0.0,
        "post_done": post_done,
        "persona_count": persona_n,
        "control_count": control_n,
        "gps_consented": gps_n,
        "archetypes": arch_counts,
    }


def get_admin_survey_data() -> list[dict]:
    """Return all participants with trait scores for survey analysis."""
    return _safe_select(
        "participants",
        "id,openness,conscientiousness,extraversion,"
        "agreeableness,neuroticism,sensation_seeking,"
        "archetype_name,survey_complete",
        "get_admin_survey_data",
    )


def get_admin_route_data() -> list[dict]:
    """Return all route choices for route activity analysis."""
    return _safe_select(
        "field_route_choices",
        "id,participant_id,origin_name,destination_name,"
        "alignment_score,routing_mode,route_rank,total_length_m,"
        "total_walk_time_s",
        "get_admin_route_data",
    )


def get_admin_gps_data() -> list[dict]:
    """Return GPS trace summaries for compliance analysis."""
    return _safe_select(
        "gps_traces",
        "id,participant_id,deviation_score,total_distance_m,duration_s,raw_point_count",
        "get_admin_gps_data",
    )


def get_admin_post_survey_data() -> list[dict]:
    """Return all post-study survey responses."""
    return _safe_select(
        "field_post_surveys",
        "id,participant_id,sus_score,custom_mean,nps_score",
        "get_admin_post_survey_data",
    )
