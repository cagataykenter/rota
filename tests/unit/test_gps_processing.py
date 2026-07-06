"""Unit tests for GPS trace processing pipeline (KVKK-critical)."""

from __future__ import annotations

import math

import pytest

from src.core.gps_processing import (
    DEFAULT_GRID_SIZE_M,
    DEFAULT_K_ANONYMITY,
    EARTH_RADIUS_M,
    GPSPoint,
    GPSTrace,
    apply_k_anonymity,
    clean_trace,
    compute_deviation_score,
    extract_features,
    haversine_distance,
    process_trace,
    spatial_cloak,
)

# --- Helpers ------------------------------------------------------------------

BASE_LAT, BASE_LON = 41.084, 29.05  # Bogazici South Campus
DEG_PER_M_LON = (180.0 / math.pi) / (EARTH_RADIUS_M * math.cos(math.radians(BASE_LAT)))

EXPECTED_FEATURE_KEYS = {
    "total_distance_m",
    "duration_s",
    "avg_speed_ms",
    "max_speed_ms",
    "n_stops",
    "straightness_ratio",
}


def _pt(
    lat: float = BASE_LAT, lon: float = BASE_LON, ts: float = 0.0, acc: float = 10.0
) -> GPSPoint:
    return GPSPoint(lat=lat, lon=lon, timestamp=ts, accuracy_m=acc)


def _tr(points: list[GPSPoint], pid: str = "P001", rid: str | None = "R001") -> GPSTrace:
    return GPSTrace(participant_id=pid, points=points, route_id=rid)


def _walk(n: int = 5, step_m: float = 50.0) -> GPSTrace:
    """Straight east-walking trace with 10 s intervals."""
    pts = [_pt(lon=BASE_LON + i * step_m * DEG_PER_M_LON, ts=i * 10.0) for i in range(n)]
    return _tr(pts)


def _on_route() -> tuple[GPSTrace, list[tuple[float, float]]]:
    """Trace lying exactly on a short route polyline."""
    route = [(BASE_LAT, BASE_LON), (BASE_LAT, BASE_LON + 0.001)]
    pts = [
        _pt(lon=BASE_LON, ts=0.0),
        _pt(lon=BASE_LON + 0.0005, ts=5.0),
        _pt(lon=BASE_LON + 0.001, ts=10.0),
    ]
    return _tr(pts), route


def _identical_traces(n: int) -> list[GPSTrace]:
    pts = [_pt(ts=0.0), _pt(ts=1.0)]
    return [_tr(pts, pid=f"P{i:03d}") for i in range(n)]


# --- haversine_distance -------------------------------------------------------


def test_haversine_distance_same_point_returns_zero():
    assert haversine_distance(BASE_LAT, BASE_LON, BASE_LAT, BASE_LON) == 0.0


def test_haversine_distance_known_pair_within_tolerance():
    dist = haversine_distance(0.0, 0.0, 1.0, 0.0)
    assert 111_000 < dist < 111_400


def test_haversine_distance_symmetric():
    d1 = haversine_distance(41.0, 29.0, 41.1, 29.1)
    d2 = haversine_distance(41.1, 29.1, 41.0, 29.0)
    assert d1 == pytest.approx(d2, abs=1e-6)


def test_haversine_distance_short_campus_segment():
    deg = (50.0 / EARTH_RADIUS_M) * (180.0 / math.pi) / math.cos(math.radians(BASE_LAT))
    dist = haversine_distance(BASE_LAT, BASE_LON, BASE_LAT, BASE_LON + deg)
    assert dist == pytest.approx(50.0, abs=1.0)


# --- clean_trace --------------------------------------------------------------


def test_clean_trace_removes_poor_accuracy():
    pts = [_pt(ts=0.0, acc=10.0), _pt(ts=1.0, acc=100.0), _pt(ts=2.0, acc=25.0)]
    cleaned = clean_trace(_tr(pts))
    assert len(cleaned.points) == 2


def test_clean_trace_removes_speed_outliers():
    far_lon = BASE_LON + 0.01  # ~1000 m away
    pts = [_pt(ts=0.0), _pt(lon=far_lon, ts=1.0), _pt(ts=2.0)]
    cleaned = clean_trace(_tr(pts))
    assert all(p.lon != far_lon for p in cleaned.points)


def test_clean_trace_interpolates_large_gap():
    pts = [_pt(ts=0.0), _pt(ts=60.0)]  # 60 s gap > threshold (30 s)
    cleaned = clean_trace(_tr(pts))
    assert len(cleaned.points) > 2


def test_clean_trace_preserves_metadata():
    cleaned = clean_trace(_tr([_pt()], pid="P042", rid="R99"))
    assert cleaned.participant_id == "P042"
    assert cleaned.route_id == "R99"


def test_clean_trace_empty_trace_returns_empty():
    assert clean_trace(_tr([])).points == []


def test_clean_trace_single_point_preserved():
    assert len(clean_trace(_tr([_pt()])).points) == 1


def test_clean_trace_sorts_by_timestamp():
    pts = [_pt(ts=3.0), _pt(ts=1.0), _pt(ts=2.0)]
    timestamps = [p.timestamp for p in clean_trace(_tr(pts)).points]
    assert timestamps == sorted(timestamps)


# --- spatial_cloak ------------------------------------------------------------


def test_spatial_cloak_snaps_to_grid():
    cloaked = spatial_cloak(_tr([_pt()]))
    grid_deg = DEFAULT_GRID_SIZE_M / EARTH_RADIUS_M * (180.0 / math.pi)
    p = cloaked.points[0]
    cell_lat = math.floor(BASE_LAT / grid_deg)
    cell_lon = math.floor(BASE_LON / grid_deg)
    assert p.lat == pytest.approx((cell_lat + 0.5) * grid_deg, abs=1e-10)
    assert p.lon == pytest.approx((cell_lon + 0.5) * grid_deg, abs=1e-10)


def test_spatial_cloak_nearby_points_share_cell():
    deg = 10.0 / (EARTH_RADIUS_M * math.cos(math.radians(BASE_LAT)))
    pts = [_pt(ts=0.0), _pt(lon=BASE_LON + deg, ts=1.0)]
    cloaked = spatial_cloak(_tr(pts))
    assert cloaked.points[0].lat == cloaked.points[1].lat
    assert cloaked.points[0].lon == cloaked.points[1].lon


def test_spatial_cloak_preserves_timestamp_and_accuracy():
    cloaked = spatial_cloak(_tr([_pt(ts=42.0, acc=15.0)]))
    assert cloaked.points[0].timestamp == 42.0
    assert cloaked.points[0].accuracy_m == 15.0


def test_spatial_cloak_empty_trace():
    assert spatial_cloak(_tr([])).points == []


def test_spatial_cloak_max_displacement_within_grid():
    cloaked = spatial_cloak(_tr([_pt()]))
    dist = haversine_distance(BASE_LAT, BASE_LON, cloaked.points[0].lat, cloaked.points[0].lon)
    max_diag_half = DEFAULT_GRID_SIZE_M * math.sqrt(2) / 2
    assert dist <= max_diag_half + 1.0


# --- apply_k_anonymity -------------------------------------------------------


def test_k_anonymity_keeps_groups_above_k():
    result = apply_k_anonymity(_identical_traces(DEFAULT_K_ANONYMITY + 1))
    assert len(result) == DEFAULT_K_ANONYMITY + 1


def test_k_anonymity_removes_groups_below_k():
    result = apply_k_anonymity(_identical_traces(DEFAULT_K_ANONYMITY - 1))
    assert len(result) == 0


def test_k_anonymity_exact_k_kept():
    result = apply_k_anonymity(_identical_traces(DEFAULT_K_ANONYMITY))
    assert len(result) == DEFAULT_K_ANONYMITY


def test_k_anonymity_mixed_groups():
    group_a = _identical_traces(6)
    far = _pt(lat=42.0, lon=30.0, ts=0.0)
    group_b = [_tr([far, _pt(ts=1.0)], pid="B0"), _tr([far, _pt(ts=1.0)], pid="B1")]
    result = apply_k_anonymity(group_a + group_b, k=5)
    assert len(result) == 6
    pids = {t.participant_id for t in result}
    assert "B0" not in pids and "B1" not in pids


def test_k_anonymity_empty_input():
    assert apply_k_anonymity([]) == []


# --- compute_deviation_score --------------------------------------------------


def test_deviation_score_on_route_near_zero():
    trace, route = _on_route()
    score = compute_deviation_score(trace, route)
    assert 0.0 <= score <= 0.05


def test_deviation_score_off_route_near_one():
    route = [(BASE_LAT, BASE_LON), (BASE_LAT, BASE_LON + 0.001)]
    pts = [_pt(lat=BASE_LAT + 0.01, ts=float(i)) for i in range(3)]
    score = compute_deviation_score(_tr(pts), route)
    assert 0.9 <= score <= 1.0


def test_deviation_score_range_zero_to_one():
    trace, route = _on_route()
    assert 0.0 <= compute_deviation_score(trace, route) <= 1.0


def test_deviation_score_empty_trace_returns_one():
    route = [(BASE_LAT, BASE_LON), (BASE_LAT, BASE_LON + 0.001)]
    assert compute_deviation_score(_tr([]), route) == 1.0


def test_deviation_score_single_route_point_returns_one():
    assert compute_deviation_score(_tr([_pt()]), [(BASE_LAT, BASE_LON)]) == 1.0


# --- extract_features ---------------------------------------------------------


def test_extract_features_returns_all_keys():
    assert set(extract_features(_walk()).keys()) == EXPECTED_FEATURE_KEYS


def test_extract_features_short_trace_returns_zeros():
    features = extract_features(_tr([_pt(), _pt(ts=1)]))
    assert features["total_distance_m"] == 0.0
    assert features["duration_s"] == 0.0
    assert set(features.keys()) == EXPECTED_FEATURE_KEYS


def test_extract_features_empty_trace_returns_zeros():
    features = extract_features(_tr([]))
    assert all(v == 0.0 for v in features.values())


def test_extract_features_straight_walk_ratio_near_one():
    features = extract_features(_walk(n=10))
    assert features["straightness_ratio"] == pytest.approx(1.0, abs=0.01)


def test_extract_features_distance_positive_for_movement():
    features = extract_features(_walk())
    assert features["total_distance_m"] > 0.0
    assert features["duration_s"] > 0.0
    assert features["avg_speed_ms"] > 0.0


def test_extract_features_all_identical_points():
    pts = [_pt(ts=float(i)) for i in range(5)]
    features = extract_features(_tr(pts))
    assert features["total_distance_m"] == 0.0
    assert features["straightness_ratio"] == 0.0


# --- process_trace (full pipeline) -------------------------------------------


def test_process_trace_returns_correct_type():
    trace, route = _on_route()
    result = process_trace(trace, route)
    assert result.participant_id == "P001"
    assert result.route_id == "R001"
    assert 0.0 <= result.deviation_score <= 1.0
    assert set(result.features.keys()) == EXPECTED_FEATURE_KEYS


def test_process_trace_raw_count_matches_input():
    route = [(BASE_LAT, BASE_LON), (BASE_LAT, BASE_LON + 0.01)]
    result = process_trace(_walk(n=8), route)
    assert result.raw_point_count == 8


def test_process_trace_empty_trace_handled():
    route = [(BASE_LAT, BASE_LON), (BASE_LAT, BASE_LON + 0.001)]
    result = process_trace(_tr([]), route)
    assert result.raw_point_count == 0
    assert result.cleaned_point_count == 0
    assert result.deviation_score == 1.0
