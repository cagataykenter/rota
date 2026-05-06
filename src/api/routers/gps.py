"""GPS trace ingest endpoint with auth, validation, rate limiting, and spatial cloaking."""

from __future__ import annotations

import hmac
import logging
import os
import time
from collections import defaultdict

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/gps", tags=["gps"])

# Bogazici campus bounding box
_LAT_MIN = 41.077
_LAT_MAX = 41.097
_LON_MIN = 29.034
_LON_MAX = 29.058

# Rate limiting: max points per participant per day
_MAX_POINTS_PER_DAY = 2000
_rate_limits: dict[str, dict[str, int | float]] = defaultdict(
    lambda: {"count": 0, "reset_at": 0.0}
)


def _verify_bearer_token(
    authorization: str | None = Header(default=None),
) -> str:
    """Validate Bearer token from Authorization header.

    Uses ``hmac.compare_digest`` to defeat timing attacks; the previous
    ``!=`` comparison leaks token length/contents under network timing.
    """
    expected = os.environ.get("GPS_AUTH_TOKEN")
    if not expected:
        raise HTTPException(
            status_code=500,
            detail="GPS_AUTH_TOKEN not configured on server",
        )
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization header")
    parts = authorization.split(" ", maxsplit=1)
    if len(parts) != 2 or parts[0] != "Bearer":
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    if not hmac.compare_digest(parts[1], expected):
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return parts[1]


def _check_rate_limit(participant_id: str, point_count: int) -> None:
    """Enforce per-participant daily rate limit."""
    now = time.time()
    bucket = _rate_limits[participant_id]
    # Reset if past the reset window (24h)
    if now >= bucket["reset_at"]:
        bucket["count"] = 0
        bucket["reset_at"] = now + 86400
    if int(bucket["count"]) + point_count > _MAX_POINTS_PER_DAY:
        raise HTTPException(
            status_code=429,
            detail=(
                f"Rate limit exceeded for {participant_id}: "
                f"max {_MAX_POINTS_PER_DAY} points per day"
            ),
        )
    bucket["count"] = int(bucket["count"]) + point_count


def _filter_campus_bounds(
    points: list[GPSPointInput],
) -> tuple[list[GPSPointInput], int]:
    """Keep only points within the Bogazici campus bounding box."""
    valid = []
    rejected = 0
    for p in points:
        if _LAT_MIN <= p.lat <= _LAT_MAX and _LON_MIN <= p.lon <= _LON_MAX:
            valid.append(p)
        else:
            rejected += 1
    if rejected:
        logger.warning("Rejected %d GPS points outside campus bounds", rejected)
    return valid, rejected


class GPSPointInput(BaseModel):
    lat: float
    lon: float
    timestamp: float
    accuracy_m: float


class GPSBatchRequest(BaseModel):
    participant_id: str
    route_choice_id: str | None = None
    points: list[GPSPointInput]


class GPSBatchResponse(BaseModel):
    status: str
    raw_count: int
    cloaked_count: int
    rejected_count: int = 0
    message: str = ""


@router.post("/ingest", response_model=GPSBatchResponse)
def ingest_gps(
    batch: GPSBatchRequest,
    _token: str = Depends(_verify_bearer_token),
) -> GPSBatchResponse:
    """Receive GPS points, cloak immediately, store in Supabase.

    Raw points are never stored — only 50m grid-cloaked versions.
    """
    from src.core.gps_processing import GPSPoint, GPSTrace, spatial_cloak

    raw_count = len(batch.points)

    # Rate limiting
    _check_rate_limit(batch.participant_id, raw_count)

    # Validate coordinate bounds
    valid_points, rejected_count = _filter_campus_bounds(batch.points)

    if not valid_points:
        return GPSBatchResponse(
            status="error",
            raw_count=raw_count,
            cloaked_count=0,
            rejected_count=rejected_count,
            message="All points outside campus bounds",
        )

    gps_points = [
        GPSPoint(
            lat=p.lat,
            lon=p.lon,
            timestamp=p.timestamp,
            accuracy_m=p.accuracy_m,
        )
        for p in valid_points
    ]

    trace = GPSTrace(
        participant_id=batch.participant_id,
        points=gps_points,
    )

    cloaked = spatial_cloak(trace)

    cloaked_dicts = [
        {
            "lat": p.lat,
            "lon": p.lon,
            "timestamp": p.timestamp,
            "accuracy_m": p.accuracy_m,
        }
        for p in cloaked.points
    ]

    status = "ok"
    message = ""

    if rejected_count > 0:
        status = "partial"
        message = f"{rejected_count} points rejected (outside campus bounds)"

    try:
        from src.api.supabase_client import save_gps_trace

        save_gps_trace(
            participant_id=batch.participant_id,
            route_choice_id=batch.route_choice_id,
            cloaked_points=cloaked_dicts,
            raw_point_count=raw_count,
            cleaned_point_count=len(cloaked.points),
        )
    except Exception:
        logger.exception(
            "Failed to save GPS trace for participant %s",
            batch.participant_id,
        )
        status = "partial" if status == "ok" else status
        message = (
            f"{message}; " if message else ""
        ) + "Storage unavailable, points not persisted"

    return GPSBatchResponse(
        status=status,
        raw_count=raw_count,
        cloaked_count=len(cloaked.points),
        rejected_count=rejected_count,
        message=message,
    )
