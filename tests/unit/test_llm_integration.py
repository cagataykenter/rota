"""Tests for LLM simulation integration components."""

from __future__ import annotations

import numpy as np
import pytest

from src.llm.cache import ReRankCache
from src.llm.context import (
    WEATHER_SCENARIOS,
    generate_simulation_context,
)
from src.llm.reranker import RankedRoute, RoutingContext

# ---------------------------------------------------------------------------
# Context generation
# ---------------------------------------------------------------------------


class TestSimulationContext:
    def test_morning_is_not_dark(self) -> None:
        ctx = generate_simulation_context(10 * 60, rng=np.random.default_rng(42))
        assert ctx.is_dark is False
        assert ctx.time_of_day == "10:00"

    def test_night_is_dark(self) -> None:
        ctx = generate_simulation_context(20 * 60, rng=np.random.default_rng(42))
        assert ctx.is_dark is True

    def test_early_morning_dark(self) -> None:
        ctx = generate_simulation_context(6 * 60, rng=np.random.default_rng(42))
        assert ctx.is_dark is True

    def test_weather_override(self) -> None:
        ctx = generate_simulation_context(
            12 * 60, rng=np.random.default_rng(42), weather_override="rainy"
        )
        assert ctx.weather == "rainy"

    def test_random_weather_is_valid(self) -> None:
        valid = {str(s["weather"]) for s in WEATHER_SCENARIOS}
        for seed in range(20):
            ctx = generate_simulation_context(12 * 60, rng=np.random.default_rng(seed))
            assert ctx.weather in valid

    def test_time_formatting(self) -> None:
        ctx = generate_simulation_context(8 * 60 + 30)
        assert ctx.time_of_day == "08:30"

    def test_temperature_is_numeric(self) -> None:
        ctx = generate_simulation_context(12 * 60, rng=np.random.default_rng(42))
        assert isinstance(ctx.temperature_c, float)


# ---------------------------------------------------------------------------
# Cache
# ---------------------------------------------------------------------------


class TestReRankCache:
    def setup_method(self) -> None:
        self.cache = ReRankCache()
        self.ctx = RoutingContext(
            weather="rainy",
            temperature_c=12.0,
            time_of_day="10:00",
            is_dark=False,
        )
        self.ranked = [
            RankedRoute(0, 0, 0.9, "Best route"),
            RankedRoute(1, 1, 0.7, "Second route"),
        ]

    def test_miss_returns_none(self) -> None:
        result = self.cache.get("Explorer", self.ctx)
        assert result is None
        assert self.cache.misses == 1

    def test_put_then_get(self) -> None:
        self.cache.put("Explorer", self.ctx, self.ranked)
        result = self.cache.get("Explorer", self.ctx)
        assert result is not None
        assert len(result) == 2
        assert self.cache.hits == 1

    def test_different_archetype_is_miss(self) -> None:
        self.cache.put("Explorer", self.ctx, self.ranked)
        result = self.cache.get("Anxious Walker", self.ctx)
        assert result is None

    def test_different_weather_is_miss(self) -> None:
        self.cache.put("Explorer", self.ctx, self.ranked)
        sunny_ctx = RoutingContext(
            weather="sunny",
            temperature_c=25.0,
            time_of_day="10:00",
            is_dark=False,
        )
        result = self.cache.get("Explorer", sunny_ctx)
        assert result is None

    def test_hit_rate(self) -> None:
        self.cache.put("Explorer", self.ctx, self.ranked)
        self.cache.get("Explorer", self.ctx)  # hit
        self.cache.get("Explorer", self.ctx)  # hit
        self.cache.get("Other", self.ctx)  # miss
        assert self.cache.hit_rate == pytest.approx(2 / 3)

    def test_clear(self) -> None:
        self.cache.put("Explorer", self.ctx, self.ranked)
        self.cache.clear()
        assert self.cache.size == 0
        assert self.cache.hits == 0

    def test_size(self) -> None:
        ctx2 = RoutingContext(
            weather="sunny", temperature_c=25.0, time_of_day="14:00", is_dark=False
        )
        self.cache.put("Explorer", self.ctx, self.ranked)
        self.cache.put("Explorer", ctx2, self.ranked)
        assert self.cache.size == 2

    def test_same_archetype_different_darkness(self) -> None:
        dark_ctx = RoutingContext(
            weather="rainy",
            temperature_c=12.0,
            time_of_day="20:00",
            is_dark=True,
        )
        self.cache.put("Explorer", self.ctx, self.ranked)
        result = self.cache.get("Explorer", dark_ctx)
        assert result is None  # different key (is_dark differs)
