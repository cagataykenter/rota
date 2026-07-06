"""GPS trace processing pipeline for field pilot.

Implements trace cleaning, KVKK-compliant anonymization (spatial cloaking +
k-anonymity), route deviation scoring (D = 1 - |GPS ∩ Buffer| / |GPS|),
and feature extraction for post-study analysis.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from itertools import pairwise

# --- Constants ---------------------------------------------------------------
EARTH_RADIUS_M = 6_371_000.0
MAX_ACCURACY_M = 50.0
MAX_WALK_SPEED_MS = 10.0
GAP_THRESHOLD_S = 30.0
INTERPOLATION_INTERVAL_S = 5.0
STOP_SPEED_THRESHOLD_MS = 0.3
MIN_TRACE_POINTS = 3
DEFAULT_BUFFER_M = 30.0
DEFAULT_GRID_SIZE_M = 50.0
DEFAULT_K_ANONYMITY = 5

# --- Data classes ------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class GPSPoint:
    """A single GPS observation."""

    lat: float
    lon: float
    timestamp: float
    accuracy_m: float


@dataclass(slots=True)
class GPSTrace:
    """Ordered sequence of GPS points for one trip."""

    participant_id: str
    points: list[GPSPoint]
    route_id: str | None = None


@dataclass(frozen=True, slots=True)
class TraceProcessingResult:
    """Output of the full processing pipeline for one trace."""

    participant_id: str
    route_id: str | None
    deviation_score: float
    features: dict[str, float]
    cleaned_point_count: int
    raw_point_count: int


# --- Geometry helpers --------------------------------------------------------


def haversine_distance(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
) -> float:
    """Return great-circle distance in meters between two WGS-84 points."""
    rlat1, rlon1 = math.radians(lat1), math.radians(lon1)
    rlat2, rlon2 = math.radians(lat2), math.radians(lon2)
    dlat = rlat2 - rlat1
    dlon = rlon2 - rlon1
    a = math.sin(dlat / 2.0) ** 2 + math.cos(rlat1) * math.cos(rlat2) * math.sin(dlon / 2.0) ** 2
    return EARTH_RADIUS_M * 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))


def point_to_segment_distance(
    point: tuple[float, float],
    seg_start: tuple[float, float],
    seg_end: tuple[float, float],
) -> float:
    """Return minimum distance in meters from *point* to line segment.

    Uses flat-Earth projection (adequate for campus scale < 5 km).
    """
    py, px = point
    ay, ax = seg_start
    by, bx = seg_end
    cos_lat = math.cos(math.radians(py))
    dx_ab = (bx - ax) * cos_lat
    dy_ab = by - ay
    dx_ap = (px - ax) * cos_lat
    dy_ap = py - ay
    seg_len_sq = dx_ab * dx_ab + dy_ab * dy_ab
    if seg_len_sq < 1e-18:
        return haversine_distance(py, px, ay, ax)
    t = max(0.0, min(1.0, (dx_ap * dx_ab + dy_ap * dy_ab) / seg_len_sq))
    proj_lat = ay + t * dy_ab
    proj_lon = ax + t * (bx - ax)
    return haversine_distance(py, px, proj_lat, proj_lon)


# --- Cleaning ----------------------------------------------------------------


def _filter_speed_outliers(points: list[GPSPoint]) -> list[GPSPoint]:
    """Remove points implying speed > MAX_WALK_SPEED_MS between neighbours."""
    if len(points) < 2:
        return list(points)
    kept: list[GPSPoint] = [points[0]]
    for prev, curr in pairwise(points):
        dt = curr.timestamp - prev.timestamp
        if dt <= 0:
            continue
        dist = haversine_distance(prev.lat, prev.lon, curr.lat, curr.lon)
        if dist / dt <= MAX_WALK_SPEED_MS:
            kept.append(curr)
    return kept


def _interpolate_gaps(points: list[GPSPoint]) -> list[GPSPoint]:
    """Linearly interpolate gaps longer than GAP_THRESHOLD_S."""
    if len(points) < 2:
        return list(points)
    result: list[GPSPoint] = [points[0]]
    for prev, curr in pairwise(points):
        gap = curr.timestamp - prev.timestamp
        if gap > GAP_THRESHOLD_S:
            n_fill = int(gap / INTERPOLATION_INTERVAL_S) - 1
            for i in range(1, n_fill + 1):
                frac = i / (n_fill + 1)
                result.append(
                    GPSPoint(
                        lat=prev.lat + frac * (curr.lat - prev.lat),
                        lon=prev.lon + frac * (curr.lon - prev.lon),
                        timestamp=prev.timestamp + frac * gap,
                        accuracy_m=(prev.accuracy_m + curr.accuracy_m) / 2.0,
                    )
                )
        result.append(curr)
    return result


def clean_trace(
    trace: GPSTrace,
    *,
    max_accuracy_m: float = MAX_ACCURACY_M,
    max_speed_ms: float = MAX_WALK_SPEED_MS,
) -> GPSTrace:
    """Clean a raw GPS trace: accuracy filter, speed filter, gap fill."""
    pts = sorted(trace.points, key=lambda p: p.timestamp)
    pts = [p for p in pts if p.accuracy_m <= max_accuracy_m]
    pts = _filter_speed_outliers(pts)
    pts = _interpolate_gaps(pts)
    return GPSTrace(
        participant_id=trace.participant_id,
        points=pts,
        route_id=trace.route_id,
    )


# --- Anonymization (KVKK compliance) ----------------------------------------


def spatial_cloak(
    trace: GPSTrace,
    grid_size_m: float = DEFAULT_GRID_SIZE_M,
) -> GPSTrace:
    """Snap each point to center of a grid cell for spatial cloaking."""
    grid_deg = grid_size_m / EARTH_RADIUS_M * (180.0 / math.pi)
    cloaked: list[GPSPoint] = []
    for p in trace.points:
        snapped_lat = (math.floor(p.lat / grid_deg) + 0.5) * grid_deg
        snapped_lon = (math.floor(p.lon / grid_deg) + 0.5) * grid_deg
        cloaked.append(
            GPSPoint(
                lat=snapped_lat,
                lon=snapped_lon,
                timestamp=p.timestamp,
                accuracy_m=p.accuracy_m,
            )
        )
    return GPSTrace(
        participant_id=trace.participant_id,
        points=cloaked,
        route_id=trace.route_id,
    )


def _cell_key(p: GPSPoint, grid_deg: float) -> tuple[int, int]:
    return (math.floor(p.lat / grid_deg), math.floor(p.lon / grid_deg))


def apply_k_anonymity(
    traces: list[GPSTrace],
    k: int = DEFAULT_K_ANONYMITY,
    grid_size_m: float = DEFAULT_GRID_SIZE_M,
) -> list[GPSTrace]:
    """Keep only traces whose cell-sequence group has >= k members."""
    grid_deg = grid_size_m / EARTH_RADIUS_M * (180.0 / math.pi)
    groups: dict[tuple[tuple[int, int], ...], list[GPSTrace]] = {}
    for trace in traces:
        seq = tuple(_cell_key(p, grid_deg) for p in trace.points)
        groups.setdefault(seq, []).append(trace)
    result: list[GPSTrace] = []
    for group in groups.values():
        if len(group) >= k:
            result.extend(group)
    return result


# --- Deviation scoring -------------------------------------------------------


def compute_deviation_score(
    trace: GPSTrace,
    route_points: list[tuple[float, float]],
    buffer_m: float = DEFAULT_BUFFER_M,
) -> float:
    """Compute route deviation: D = 1 - (|GPS in buffer| / |GPS|).

    Returns value in [0, 1] where 0 = perfect route compliance.
    """
    if not trace.points or len(route_points) < 2:
        return 1.0
    segments = list(pairwise(route_points))
    within_count = 0
    for p in trace.points:
        pt = (p.lat, p.lon)
        min_dist = min(point_to_segment_distance(pt, seg_s, seg_e) for seg_s, seg_e in segments)
        if min_dist <= buffer_m:
            within_count += 1
    return 1.0 - within_count / len(trace.points)


# --- Feature extraction ------------------------------------------------------


def extract_features(trace: GPSTrace) -> dict[str, float]:
    """Extract aggregate mobility features from a GPS trace.

    These features are retained after raw GPS deletion per KVKK.
    """
    pts = trace.points
    if len(pts) < MIN_TRACE_POINTS:
        return {
            "total_distance_m": 0.0,
            "duration_s": 0.0,
            "avg_speed_ms": 0.0,
            "max_speed_ms": 0.0,
            "n_stops": 0.0,
            "straightness_ratio": 0.0,
        }
    distances: list[float] = []
    speeds: list[float] = []
    for prev, curr in pairwise(pts):
        d = haversine_distance(prev.lat, prev.lon, curr.lat, curr.lon)
        dt = curr.timestamp - prev.timestamp
        distances.append(d)
        if dt > 0:
            speeds.append(d / dt)
    total_dist = sum(distances)
    duration = pts[-1].timestamp - pts[0].timestamp
    crow_fly = haversine_distance(
        pts[0].lat,
        pts[0].lon,
        pts[-1].lat,
        pts[-1].lon,
    )
    n_stops = sum(1 for s in speeds if s < STOP_SPEED_THRESHOLD_MS)
    return {
        "total_distance_m": total_dist,
        "duration_s": duration,
        "avg_speed_ms": total_dist / duration if duration > 0 else 0.0,
        "max_speed_ms": max(speeds) if speeds else 0.0,
        "n_stops": float(n_stops),
        "straightness_ratio": crow_fly / total_dist if total_dist > 0 else 0.0,
    }


# --- Full pipeline -----------------------------------------------------------


def process_trace(
    trace: GPSTrace,
    route_points: list[tuple[float, float]],
) -> TraceProcessingResult:
    """Run the full processing pipeline on a single GPS trace.

    Steps: clean -> spatial cloak -> deviation score -> extract features.
    """
    raw_count = len(trace.points)
    cleaned = clean_trace(trace)
    cloaked = spatial_cloak(cleaned)
    deviation = compute_deviation_score(cloaked, route_points)
    features = extract_features(cloaked)
    return TraceProcessingResult(
        participant_id=trace.participant_id,
        route_id=trace.route_id,
        deviation_score=deviation,
        features=features,
        cleaned_point_count=len(cleaned.points),
        raw_point_count=raw_count,
    )
