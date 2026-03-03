"""Session and event tracking for longitudinal study support.

Provides lightweight CSV-based event logging for the pilot app,
enabling retention analysis, engagement metrics, and trait stability
measurement across repeat sessions.

All data is stored with pseudonymous participant IDs per KVKK.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_LOG_DIR = Path("data/field_study/events")
DEFAULT_LOG_FILE = "session_events.csv"

EVENT_TYPES = (
    "session_start",
    "session_end",
    "survey_complete",
    "repeat_survey_complete",
    "route_request",
    "route_selected",
    "gps_trace_submitted",
    "post_survey_complete",
    "page_view",
)

CSV_COLUMNS = (
    "session_id",
    "participant_id",
    "event_type",
    "timestamp",
    "page",
    "metadata",
)


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class SessionEvent:
    """A single session event for longitudinal tracking."""

    session_id: str
    participant_id: str
    event_type: str
    timestamp: str
    page: str = ""
    metadata: str = ""

    def __post_init__(self) -> None:
        if self.event_type not in EVENT_TYPES:
            msg = f"Unknown event type: {self.event_type}. Valid: {EVENT_TYPES}"
            raise ValueError(msg)


@dataclass(frozen=True, slots=True)
class ParticipantHistory:
    """Aggregated history for one participant."""

    participant_id: str
    first_seen: str
    last_seen: str
    total_sessions: int
    route_requests: int
    survey_completions: int
    repeat_surveys: int
    total_events: int


# ---------------------------------------------------------------------------
# Event logging
# ---------------------------------------------------------------------------

def _ensure_log_file(log_path: Path) -> None:
    """Create log file with header if it doesn't exist."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    if not log_path.exists():
        with open(log_path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(CSV_COLUMNS)


def log_event(
    event: SessionEvent,
    log_dir: Path = DEFAULT_LOG_DIR,
) -> Path:
    """Append an event to the CSV event log.

    Returns:
        Path to the log file.
    """
    log_path = log_dir / DEFAULT_LOG_FILE
    _ensure_log_file(log_path)

    with open(log_path, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            event.session_id,
            event.participant_id,
            event.event_type,
            event.timestamp,
            event.page,
            event.metadata,
        ])

    return log_path


def now_iso() -> str:
    """Return current UTC time as ISO 8601 string."""
    return datetime.now(tz=UTC).isoformat()


# ---------------------------------------------------------------------------
# Event retrieval
# ---------------------------------------------------------------------------

def load_events(
    log_dir: Path = DEFAULT_LOG_DIR,
) -> list[SessionEvent]:
    """Load all events from the CSV log."""
    log_path = log_dir / DEFAULT_LOG_FILE
    if not log_path.exists():
        return []

    events: list[SessionEvent] = []
    with open(log_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            events.append(SessionEvent(
                session_id=row["session_id"],
                participant_id=row["participant_id"],
                event_type=row["event_type"],
                timestamp=row["timestamp"],
                page=row.get("page", ""),
                metadata=row.get("metadata", ""),
            ))

    return events


def get_participant_events(
    participant_id: str,
    log_dir: Path = DEFAULT_LOG_DIR,
) -> list[SessionEvent]:
    """Get all events for a specific participant."""
    return [
        e for e in load_events(log_dir)
        if e.participant_id == participant_id
    ]


# ---------------------------------------------------------------------------
# Aggregation
# ---------------------------------------------------------------------------

def get_participant_history(
    participant_id: str,
    log_dir: Path = DEFAULT_LOG_DIR,
) -> ParticipantHistory | None:
    """Compute aggregated history for a participant."""
    events = get_participant_events(participant_id, log_dir)
    if not events:
        return None

    timestamps = [e.timestamp for e in events]
    sessions = {e.session_id for e in events}
    route_requests = sum(1 for e in events if e.event_type == "route_request")
    surveys = sum(1 for e in events if e.event_type == "survey_complete")
    repeat_surveys = sum(
        1 for e in events if e.event_type == "repeat_survey_complete"
    )

    return ParticipantHistory(
        participant_id=participant_id,
        first_seen=min(timestamps),
        last_seen=max(timestamps),
        total_sessions=len(sessions),
        route_requests=route_requests,
        survey_completions=surveys,
        repeat_surveys=repeat_surveys,
        total_events=len(events),
    )


def compute_engagement_metrics(
    log_dir: Path = DEFAULT_LOG_DIR,
) -> dict[str, float]:
    """Compute aggregate engagement metrics across all participants.

    Returns:
        Dict with: total_participants, total_sessions, total_events,
        avg_sessions_per_participant, avg_events_per_session,
        repeat_survey_rate.
    """
    events = load_events(log_dir)
    if not events:
        return {
            "total_participants": 0,
            "total_sessions": 0,
            "total_events": 0,
            "avg_sessions_per_participant": 0.0,
            "avg_events_per_session": 0.0,
            "repeat_survey_rate": 0.0,
        }

    participants = {e.participant_id for e in events}
    sessions = {e.session_id for e in events}
    survey_completions = sum(
        1 for e in events if e.event_type == "survey_complete"
    )
    repeat_surveys = sum(
        1 for e in events if e.event_type == "repeat_survey_complete"
    )

    return {
        "total_participants": len(participants),
        "total_sessions": len(sessions),
        "total_events": len(events),
        "avg_sessions_per_participant": len(sessions) / len(participants),
        "avg_events_per_session": len(events) / len(sessions),
        "repeat_survey_rate": (
            repeat_surveys / survey_completions
            if survey_completions > 0 else 0.0
        ),
    }
