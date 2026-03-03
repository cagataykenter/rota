"""Tests for congestion model and speed calibration."""

from __future__ import annotations

import numpy as np
import pytest

from src.agents.congestion import (
    BPR_ALPHA,
    BPR_BETA,
    DEFAULT_CAPACITY,
    NARROW_CAPACITY,
    CongestionTracker,
    SpeedProfile,
)


class TestCongestionTracker:
    def setup_method(self) -> None:
        self.tracker = CongestionTracker()

    def test_no_volume_delay_is_one(self) -> None:
        assert self.tracker.get_delay_factor(1, 2) == 1.0

    def test_at_capacity_delay(self) -> None:
        self.tracker.set_capacity(1, 2, 20)
        for _ in range(20):
            self.tracker.add_agent(1, 2)
        factor = self.tracker.get_delay_factor(1, 2)
        expected = 1.0 + BPR_ALPHA * (1.0 ** BPR_BETA)
        assert factor == pytest.approx(expected)

    def test_above_capacity_high_delay(self) -> None:
        self.tracker.set_capacity(1, 2, 10)
        for _ in range(20):
            self.tracker.add_agent(1, 2)
        factor = self.tracker.get_delay_factor(1, 2)
        assert factor > 1.5  # volume/capacity = 2.0

    def test_congested_time(self) -> None:
        self.tracker.set_capacity(1, 2, 10)
        for _ in range(10):
            self.tracker.add_agent(1, 2)
        congested = self.tracker.get_congested_time(1, 2, 100.0)
        assert congested > 100.0

    def test_remove_agent(self) -> None:
        self.tracker.add_agent(1, 2)
        self.tracker.add_agent(1, 2)
        self.tracker.remove_agent(1, 2)
        assert self.tracker.total_volume == 1

    def test_reset_volumes(self) -> None:
        self.tracker.add_agent(1, 2)
        self.tracker.add_agent(3, 4)
        self.tracker.reset_volumes()
        assert self.tracker.total_volume == 0

    def test_congested_edges_count(self) -> None:
        self.tracker.set_capacity(1, 2, 10)
        self.tracker.set_capacity(3, 4, 10)
        for _ in range(6):
            self.tracker.add_agent(1, 2)
        for _ in range(2):
            self.tracker.add_agent(3, 4)
        assert self.tracker.congested_edges == 1  # only (1,2) > 50%

    def test_different_edges_independent(self) -> None:
        self.tracker.add_agent(1, 2)
        self.tracker.add_agent(3, 4)
        assert self.tracker.get_delay_factor(1, 2) != self.tracker.get_delay_factor(5, 6)


class TestSpeedProfile:
    def test_default_factor_is_one(self) -> None:
        sp = SpeedProfile()
        assert sp.base_factor == 1.0

    def test_high_ss_faster(self) -> None:
        # High sensation seeking → faster
        persona = np.array([0.5, 0.5, 0.5, 0.5, 0.5, 0.9])
        sp = SpeedProfile.from_persona(persona)
        assert sp.base_factor > 1.0

    def test_high_n_slower(self) -> None:
        # High neuroticism → slower
        persona = np.array([0.5, 0.5, 0.5, 0.5, 0.9, 0.5])
        sp = SpeedProfile.from_persona(persona)
        assert sp.base_factor < 1.0

    def test_factor_clamped(self) -> None:
        # Extreme values should be clamped to [0.7, 1.3]
        extreme = np.array([1.0, 1.0, 1.0, 1.0, 0.0, 1.0])
        sp = SpeedProfile.from_persona(extreme)
        assert 0.7 <= sp.base_factor <= 1.3

    def test_get_speed(self) -> None:
        sp = SpeedProfile(base_factor=1.1)
        assert sp.get_speed(1.25) == pytest.approx(1.375)
