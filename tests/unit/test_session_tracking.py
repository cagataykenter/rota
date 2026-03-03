"""Tests for session tracking and longitudinal study support."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.api.session_tracking import (
    CSV_COLUMNS,
    EVENT_TYPES,
    ParticipantHistory,
    SessionEvent,
    compute_engagement_metrics,
    get_participant_events,
    get_participant_history,
    load_events,
    log_event,
    now_iso,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def log_dir(tmp_path: Path) -> Path:
    return tmp_path / "events"


def _make_event(
    *,
    session_id: str = "sess_001",
    participant_id: str = "p_abc",
    event_type: str = "session_start",
    page: str = "",
    metadata: str = "",
) -> SessionEvent:
    return SessionEvent(
        session_id=session_id,
        participant_id=participant_id,
        event_type=event_type,
        timestamp=now_iso(),
        page=page,
        metadata=metadata,
    )


# ---------------------------------------------------------------------------
# SessionEvent validation
# ---------------------------------------------------------------------------

class TestSessionEvent:
    def test_valid_event(self) -> None:
        event = _make_event()
        assert event.event_type == "session_start"

    def test_invalid_event_type_raises(self) -> None:
        with pytest.raises(ValueError, match="Unknown event type"):
            SessionEvent(
                session_id="s1",
                participant_id="p1",
                event_type="invalid_type",
                timestamp=now_iso(),
            )

    def test_all_event_types_valid(self) -> None:
        for event_type in EVENT_TYPES:
            event = SessionEvent(
                session_id="s1",
                participant_id="p1",
                event_type=event_type,
                timestamp=now_iso(),
            )
            assert event.event_type == event_type


# ---------------------------------------------------------------------------
# Event logging and retrieval
# ---------------------------------------------------------------------------

class TestLogAndLoad:
    def test_log_creates_file(self, log_dir: Path) -> None:
        event = _make_event()
        path = log_event(event, log_dir=log_dir)
        assert path.exists()

    def test_log_creates_header(self, log_dir: Path) -> None:
        event = _make_event()
        path = log_event(event, log_dir=log_dir)
        with open(path) as f:
            header = f.readline().strip()
        assert header == ",".join(CSV_COLUMNS)

    def test_roundtrip(self, log_dir: Path) -> None:
        event = _make_event(participant_id="p_test", event_type="route_request")
        log_event(event, log_dir=log_dir)
        events = load_events(log_dir)
        assert len(events) == 1
        assert events[0].participant_id == "p_test"
        assert events[0].event_type == "route_request"

    def test_multiple_events(self, log_dir: Path) -> None:
        for i in range(5):
            log_event(
                _make_event(session_id=f"sess_{i}", event_type="page_view"),
                log_dir=log_dir,
            )
        events = load_events(log_dir)
        assert len(events) == 5

    def test_load_empty_dir(self, log_dir: Path) -> None:
        events = load_events(log_dir)
        assert events == []


# ---------------------------------------------------------------------------
# Participant filtering
# ---------------------------------------------------------------------------

class TestGetParticipantEvents:
    def test_filters_by_participant(self, log_dir: Path) -> None:
        log_event(_make_event(participant_id="alice"), log_dir=log_dir)
        log_event(_make_event(participant_id="bob"), log_dir=log_dir)
        log_event(_make_event(participant_id="alice"), log_dir=log_dir)

        alice_events = get_participant_events("alice", log_dir)
        assert len(alice_events) == 2

        bob_events = get_participant_events("bob", log_dir)
        assert len(bob_events) == 1

    def test_nonexistent_participant(self, log_dir: Path) -> None:
        log_event(_make_event(participant_id="alice"), log_dir=log_dir)
        events = get_participant_events("nobody", log_dir)
        assert events == []


# ---------------------------------------------------------------------------
# Participant history
# ---------------------------------------------------------------------------

class TestGetParticipantHistory:
    def test_basic_history(self, log_dir: Path) -> None:
        log_event(
            _make_event(
                session_id="s1", participant_id="p1",
                event_type="session_start",
            ),
            log_dir=log_dir,
        )
        log_event(
            _make_event(
                session_id="s1", participant_id="p1",
                event_type="survey_complete",
            ),
            log_dir=log_dir,
        )
        log_event(
            _make_event(
                session_id="s2", participant_id="p1",
                event_type="route_request",
            ),
            log_dir=log_dir,
        )

        history = get_participant_history("p1", log_dir)
        assert history is not None
        assert isinstance(history, ParticipantHistory)
        assert history.total_sessions == 2
        assert history.total_events == 3
        assert history.route_requests == 1
        assert history.survey_completions == 1

    def test_nonexistent_participant(self, log_dir: Path) -> None:
        assert get_participant_history("nobody", log_dir) is None

    def test_repeat_surveys_counted(self, log_dir: Path) -> None:
        log_event(
            _make_event(
                session_id="s1", participant_id="p1",
                event_type="survey_complete",
            ),
            log_dir=log_dir,
        )
        log_event(
            _make_event(
                session_id="s2", participant_id="p1",
                event_type="repeat_survey_complete",
            ),
            log_dir=log_dir,
        )
        log_event(
            _make_event(
                session_id="s3", participant_id="p1",
                event_type="repeat_survey_complete",
            ),
            log_dir=log_dir,
        )

        history = get_participant_history("p1", log_dir)
        assert history is not None
        assert history.survey_completions == 1
        assert history.repeat_surveys == 2


# ---------------------------------------------------------------------------
# Engagement metrics
# ---------------------------------------------------------------------------

class TestEngagementMetrics:
    def test_empty_log(self, log_dir: Path) -> None:
        metrics = compute_engagement_metrics(log_dir)
        assert metrics["total_participants"] == 0
        assert metrics["total_events"] == 0

    def test_basic_metrics(self, log_dir: Path) -> None:
        # 2 participants, 3 sessions, 4 events
        log_event(
            _make_event(session_id="s1", participant_id="alice",
                        event_type="session_start"),
            log_dir=log_dir,
        )
        log_event(
            _make_event(session_id="s1", participant_id="alice",
                        event_type="survey_complete"),
            log_dir=log_dir,
        )
        log_event(
            _make_event(session_id="s2", participant_id="bob",
                        event_type="session_start"),
            log_dir=log_dir,
        )
        log_event(
            _make_event(session_id="s3", participant_id="alice",
                        event_type="repeat_survey_complete"),
            log_dir=log_dir,
        )

        metrics = compute_engagement_metrics(log_dir)
        assert metrics["total_participants"] == 2
        assert metrics["total_sessions"] == 3
        assert metrics["total_events"] == 4
        assert metrics["avg_sessions_per_participant"] == pytest.approx(1.5)
        assert metrics["repeat_survey_rate"] == pytest.approx(1.0)
