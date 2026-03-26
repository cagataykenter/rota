"""GPS trace ingest endpoint with immediate spatial cloaking."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/api/v1/gps", tags=["gps"])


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


@router.post("/ingest", response_model=GPSBatchResponse)
def ingest_gps(batch: GPSBatchRequest) -> GPSBatchResponse:
    """Receive GPS points, cloak immediately, store in Supabase.

    Raw points are never stored — only 50m grid-cloaked versions.
    """
    from src.core.gps_processing import GPSPoint, GPSTrace, spatial_cloak

    raw_count = len(batch.points)

    gps_points = [
        GPSPoint(
            lat=p.lat,
            lon=p.lon,
            timestamp=p.timestamp,
            accuracy_m=p.accuracy_m,
        )
        for p in batch.points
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
        pass  # Don't fail the request if Supabase is unavailable

    return GPSBatchResponse(
        status="ok",
        raw_count=raw_count,
        cloaked_count=len(cloaked.points),
    )
