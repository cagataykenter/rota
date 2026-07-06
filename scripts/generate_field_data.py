"""Generate synthetic field study data for the 2-week pilot evaluation.

Simulates 80 participants (40 persona, 40 control) with TIPI-TR survey
responses, GPS traces, route choices, and post-study surveys.

Usage: .venv/bin/python scripts/generate_field_data.py
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
from _field_data_config import (
    ARCHETYPE_MOBILITY_MEANS,
    ARCHETYPE_NAMES,
    ARCHETYPE_TIPI_MEANS,
    CAMPUS_WAYPOINTS,
    DESTINATIONS,
    N_PARTICIPANTS,
    OPEN_TEXT_POOL,
    OUTPUT_DIR,
    POST_SURVEY_COUNT,
    ROUTE_NAMES,
    SEED,
    STUDY_DURATION_DAYS,
    TYPICAL_HOURS,
)


def _generate_participant_ids(rng: np.random.Generator) -> list[str]:
    """Generate deterministic participant IDs as 12-char SHA256 hashes."""
    ids: list[str] = []
    for i in range(N_PARTICIPANTS):
        raw = f"rota-pilot-2026-participant-{i:04d}-{rng.integers(0, 10**9)}"
        ids.append(hashlib.sha256(raw.encode()).hexdigest()[:12])
    return ids


def _assign_groups(ids: list[str]) -> list[str]:
    """Assign A/B groups deterministically; force exact 50/50 balance."""
    groups: list[str] = []
    for pid in ids:
        hash_val = int(hashlib.sha256(pid.encode()).hexdigest(), 16)
        groups.append("persona" if hash_val % 2 == 0 else "control")
    if sum(1 for g in groups if g == "persona") != N_PARTICIPANTS // 2:
        half = N_PARTICIPANTS // 2
        groups = ["persona"] * half + ["control"] * half
    return groups


def _assign_archetypes(rng: np.random.Generator) -> list[str]:
    """Assign archetypes with roughly equal distribution."""
    base = (ARCHETYPE_NAMES * (N_PARTICIPANTS // len(ARCHETYPE_NAMES) + 1))[:N_PARTICIPANTS]
    rng.shuffle(base)
    return list(base)


def _generate_likert_items(
    means: list[float],
    std: float,
    rng: np.random.Generator,
    lo: int,
    hi: int,
) -> list[int]:
    """Generate Likert-scale items from per-item means with noise."""
    return [int(np.clip(round(rng.normal(m, std)), lo, hi)) for m in means]


def _tipi_to_ocean(items: list[int]) -> dict[str, float]:
    """Derive OCEAN scores from 10 TIPI-TR items, normalized to [0, 1].

    Scoring key (Gosling 2003): E=(1+R6)/2, A=(2+R7)/2, C=(3+R8)/2,
    N=(4+R9)/2, O=(5+R10)/2 where Rn = 8 - item_n.
    """
    raw = {
        "e": (items[0] + (8 - items[5])) / 2.0,
        "a": (items[1] + (8 - items[6])) / 2.0,
        "c": (items[2] + (8 - items[7])) / 2.0,
        "n": (items[3] + (8 - items[8])) / 2.0,
        "o": (items[4] + (8 - items[9])) / 2.0,
    }
    return {k: (v - 1) / 6.0 for k, v in raw.items()}


def _interpolate_segment(
    lat_s: float,
    lon_s: float,
    lat_e: float,
    lon_e: float,
    n_points: int,
    noise_std: float,
    rng: np.random.Generator,
) -> list[tuple[float, float, float]]:
    """Interpolate GPS points between two waypoints with noise and gaps."""
    results: list[tuple[float, float, float]] = []
    for j in range(n_points):
        frac = j / max(n_points - 1, 1)
        lat = lat_s + frac * (lat_e - lat_s) + rng.normal(0, noise_std)
        lon = lon_s + frac * (lon_e - lon_s) + rng.normal(0, noise_std)
        accuracy = float(rng.exponential(5.0) + 3.0)
        if rng.random() < 0.10:  # indoor gap
            continue
        if rng.random() < 0.05:  # bad GPS point
            accuracy = float(rng.uniform(30.0, 80.0))
            lat += rng.normal(0, 3e-4)
            lon += rng.normal(0, 3e-4)
        results.append((lat, lon, accuracy))
    return results


def _generate_traces(
    pid: str,
    group: str,
    rng: np.random.Generator,
    n_traces: int,
    start_date: datetime,
) -> list[dict[str, object]]:
    """Generate GPS traces for one participant along campus waypoints."""
    rows: list[dict[str, object]] = []
    noise_std = 5e-5 if group == "persona" else 8e-5
    for t in range(n_traces):
        trace_id = f"{pid}_{t:02d}"
        ts = start_date + timedelta(
            days=int(rng.integers(0, STUDY_DURATION_DAYS)),
            hours=int(rng.choice(TYPICAL_HOURS)),
        )
        wp_start = int(rng.integers(0, len(CAMPUS_WAYPOINTS) - 2))
        wp_end = wp_start + int(rng.integers(3, min(7, len(CAMPUS_WAYPOINTS) - wp_start + 1)))
        path = CAMPUS_WAYPOINTS[wp_start:wp_end]
        pt_idx = 0
        for i in range(len(path) - 1):
            pts = _interpolate_segment(
                path[i][0],
                path[i][1],
                path[i + 1][0],
                path[i + 1][1],
                int(rng.integers(6, 15)),
                noise_std,
                rng,
            )
            for lat, lon, acc in pts:
                rows.append(
                    {
                        "participant_id": pid,
                        "trace_id": trace_id,
                        "lat": round(lat, 6),
                        "lon": round(lon, 6),
                        "timestamp": (ts + timedelta(seconds=pt_idx * 10)).isoformat(),
                        "accuracy_m": round(acc, 1),
                    }
                )
                pt_idx += 1
    return rows


def _generate_route_choices(
    pid: str,
    group: str,
    rng: np.random.Generator,
    n_choices: int,
    start_date: datetime,
) -> list[dict[str, object]]:
    """Generate route choice records for one participant."""
    probs = [0.3, 0.5, 0.2] if group == "persona" else [0.5, 0.3, 0.2]
    rows: list[dict[str, object]] = []
    for _ in range(n_choices):
        ts = start_date + timedelta(
            days=int(rng.integers(0, STUDY_DURATION_DAYS)),
            hours=int(rng.choice(TYPICAL_HOURS)),
        )
        idx = int(rng.choice([0, 1, 2], p=probs))
        rows.append(
            {
                "participant_id": pid,
                "destination": str(rng.choice(DESTINATIONS)),
                "route_idx": idx,
                "route_name": ROUTE_NAMES[idx],
                "timestamp": ts.isoformat(),
                "ab_group": group,
            }
        )
    return rows


def _generate_post_survey(
    pid: str,
    group: str,
    rng: np.random.Generator,
) -> dict[str, object]:
    """Generate post-study survey (SUS, custom, NPS, commercial, open text)."""
    row: dict[str, object] = {"participant_id": pid}
    p = group == "persona"
    for i in range(1, 11):
        row[f"sus_{i}"] = int(np.clip(round(rng.normal(3.8 if p else 3.3, 0.7)), 1, 5))
    for i in range(1, 6):
        row[f"custom_{i}"] = int(np.clip(round(rng.normal(5.2 if p else 4.5, 1.0)), 1, 7))
    row["nps"] = int(np.clip(round(rng.normal(7.5 if p else 6.5, 1.5)), 0, 10))
    for i in range(1, 9):
        row[f"commercial_{i}"] = int(np.clip(round(rng.normal(4.8 if p else 4.2, 1.1)), 1, 7))
    row["open_text"] = str(rng.choice(OPEN_TEXT_POOL))
    return row


def _build_participants(
    rng: np.random.Generator,
) -> tuple[list[str], list[str], pd.DataFrame, pd.DataFrame]:
    """Build participant and survey DataFrames from archetype profiles."""
    ids = _generate_participant_ids(rng)
    groups = _assign_groups(ids)
    archetypes = _assign_archetypes(rng)
    p_rows: list[dict[str, object]] = []
    s_rows: list[dict[str, object]] = []
    for pid, group, arch in zip(ids, groups, archetypes, strict=True):
        tipi = _generate_likert_items(ARCHETYPE_TIPI_MEANS[arch], 0.9, rng, 1, 7)
        mob = _generate_likert_items(ARCHETYPE_MOBILITY_MEANS[arch], 0.8, rng, 1, 7)
        ocean = _tipi_to_ocean(tipi)
        ss = float(np.clip(((mob[1] + mob[2]) / 2.0 - 1) / 6.0, 0.0, 1.0))
        p_rows.append(
            {
                "participant_id": pid,
                "ab_group": group,
                "archetype": arch,
                **{k: round(v, 3) for k, v in ocean.items()},
                "ss": round(ss, 3),
            }
        )
        s_row: dict[str, object] = {"participant_id": pid}
        for j, val in enumerate(tipi + mob, start=1):
            s_row[f"item_{j}"] = val
        s_rows.append(s_row)
    return ids, groups, pd.DataFrame(p_rows), pd.DataFrame(s_rows)


def _write_summary(
    df_p: pd.DataFrame,
    df_gps: pd.DataFrame,
    df_rc: pd.DataFrame,
    df_post: pd.DataFrame,
    start: datetime,
    end: datetime,
) -> None:
    """Write field_study_summary.json with counts and response rates."""
    summary = {
        "study_name": "Rota Field Pilot — Bogazici University",
        "date_range": {"start": start.strftime("%Y-%m-%d"), "end": end.strftime("%Y-%m-%d")},
        "participants": {
            "total": N_PARTICIPANTS,
            "persona_group": int((df_p["ab_group"] == "persona").sum()),
            "control_group": int((df_p["ab_group"] == "control").sum()),
        },
        "archetypes": df_p["archetype"].value_counts().to_dict(),
        "gps_traces": {
            "total_points": len(df_gps),
            "unique_traces": int(df_gps["trace_id"].nunique()),
        },
        "route_choices": {"total": len(df_rc)},
        "post_survey": {
            "respondents": len(df_post),
            "response_rate": round(len(df_post) / N_PARTICIPANTS, 3),
        },
        "seed": SEED,
        "generated_at": datetime.now().isoformat(),
    }
    (OUTPUT_DIR / "field_study_summary.json").write_text(json.dumps(summary, indent=2))


def main() -> None:
    """Generate all synthetic field study data files."""
    rng = np.random.default_rng(SEED)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    start_date = datetime(2026, 5, 11)
    end_date = start_date + timedelta(days=STUDY_DURATION_DAYS)

    ids, groups, df_part, df_survey = _build_participants(rng)
    df_part.to_csv(OUTPUT_DIR / "participants.csv", index=False)
    df_survey.to_csv(OUTPUT_DIR / "survey_responses.csv", index=False)
    print(f"  participants.csv: {len(df_part)} rows", flush=True)
    print(f"  survey_responses.csv: {len(df_survey)} rows", flush=True)

    all_traces: list[dict[str, object]] = []
    for pid, grp in zip(ids, groups, strict=True):
        all_traces.extend(_generate_traces(pid, grp, rng, int(rng.integers(3, 6)), start_date))
    df_gps = pd.DataFrame(all_traces)
    df_gps.to_csv(OUTPUT_DIR / "gps_traces.csv", index=False)
    print(f"  gps_traces.csv: {len(df_gps)} rows", flush=True)

    all_choices: list[dict[str, object]] = []
    for pid, grp in zip(ids, groups, strict=True):
        all_choices.extend(
            _generate_route_choices(pid, grp, rng, int(rng.integers(3, 6)), start_date)
        )
    df_routes = pd.DataFrame(all_choices)
    df_routes.to_csv(OUTPUT_DIR / "route_choices.csv", index=False)
    print(f"  route_choices.csv: {len(df_routes)} rows", flush=True)

    resp_idx = sorted(rng.choice(N_PARTICIPANTS, size=POST_SURVEY_COUNT, replace=False))
    df_post = pd.DataFrame([_generate_post_survey(ids[i], groups[i], rng) for i in resp_idx])
    df_post.to_csv(OUTPUT_DIR / "post_survey.csv", index=False)
    print(f"  post_survey.csv: {len(df_post)} rows", flush=True)

    _write_summary(df_part, df_gps, df_routes, df_post, start_date, end_date)
    print(f"\nField study data generated in {OUTPUT_DIR}/")
    print(f"  Participants: {N_PARTICIPANTS} (40 persona, 40 control)")
    print(f"  GPS points: {len(df_gps):,} | Route choices: {len(df_routes)}")
    print(f"  Post-survey: {len(df_post)} ({len(df_post) / N_PARTICIPANTS * 100:.1f}%)")


if __name__ == "__main__":
    main()
