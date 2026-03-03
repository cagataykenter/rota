"""Unit tests for the persona model."""

from __future__ import annotations

import tempfile
from pathlib import Path

import numpy as np
import pytest

from src.core.persona import (
    DEFAULT_CONFIG,
    MobilityWeights,
    PersonaProfile,
    WeightConfig,
    derive_weights,
    generate_synthetic_personas,
)

# --- Canonical test personas ---

ANXIOUS_PERSONA = PersonaProfile(
    openness=0.2, conscientiousness=0.8, extraversion=0.3,
    agreeableness=0.5, neuroticism=0.9, sensation_seeking=0.2,
)

ADVENTUROUS_PERSONA = PersonaProfile(
    openness=0.9, conscientiousness=0.3, extraversion=0.8,
    agreeableness=0.6, neuroticism=0.1, sensation_seeking=0.8,
)

CONSCIENTIOUS_PERSONA = PersonaProfile(
    openness=0.5, conscientiousness=0.95, extraversion=0.5,
    agreeableness=0.5, neuroticism=0.3, sensation_seeking=0.4,
)

AGREEABLE_PERSONA = PersonaProfile(
    openness=0.5, conscientiousness=0.5, extraversion=0.5,
    agreeableness=0.95, neuroticism=0.3, sensation_seeking=0.4,
)

BALANCED_PERSONA = PersonaProfile(
    openness=0.5, conscientiousness=0.5, extraversion=0.5,
    agreeableness=0.5, neuroticism=0.5, sensation_seeking=0.5,
)


class TestPersonaProfile:
    def test_valid_creation(self) -> None:
        p = PersonaProfile(0.5, 0.5, 0.5, 0.5, 0.5, 0.5)
        assert p.openness == 0.5

    def test_boundary_values(self) -> None:
        p = PersonaProfile(0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        assert p.neuroticism == 0.0
        p = PersonaProfile(1.0, 1.0, 1.0, 1.0, 1.0, 1.0)
        assert p.openness == 1.0

    def test_invalid_negative_raises(self) -> None:
        with pytest.raises(ValueError, match="must be in"):
            PersonaProfile(-0.1, 0.5, 0.5, 0.5, 0.5, 0.5)

    def test_invalid_above_one_raises(self) -> None:
        with pytest.raises(ValueError, match="must be in"):
            PersonaProfile(0.5, 1.1, 0.5, 0.5, 0.5, 0.5)

    def test_invalid_sensation_seeking(self) -> None:
        with pytest.raises(ValueError, match="sensation_seeking"):
            PersonaProfile(0.5, 0.5, 0.5, 0.5, 0.5, 1.5)

    def test_vector_property(self) -> None:
        p = PersonaProfile(0.1, 0.2, 0.3, 0.4, 0.5, 0.6)
        np.testing.assert_array_almost_equal(p.vector, [0.1, 0.2, 0.3, 0.4, 0.5, 0.6])

    def test_from_vector(self) -> None:
        p = PersonaProfile.from_vector([0.1, 0.2, 0.3, 0.4, 0.5, 0.6])
        assert p.openness == pytest.approx(0.1)
        assert p.sensation_seeking == pytest.approx(0.6)

    def test_from_vector_wrong_size_raises(self) -> None:
        with pytest.raises(ValueError, match="6-element"):
            PersonaProfile.from_vector([0.1, 0.2, 0.3])

    def test_cosine_similarity_identical(self) -> None:
        assert BALANCED_PERSONA.cosine_similarity(BALANCED_PERSONA) == pytest.approx(1.0)

    def test_cosine_similarity_different(self) -> None:
        sim = ANXIOUS_PERSONA.cosine_similarity(ADVENTUROUS_PERSONA)
        assert 0.0 < sim < 1.0

    def test_frozen_immutable(self) -> None:
        with pytest.raises(AttributeError):
            BALANCED_PERSONA.openness = 0.9  # type: ignore[misc]


class TestDeriveWeights:
    def test_weights_sum_to_one(self) -> None:
        for persona in [ANXIOUS_PERSONA, ADVENTUROUS_PERSONA, CONSCIENTIOUS_PERSONA, BALANCED_PERSONA]:
            weights = derive_weights(persona)
            total = sum(weights.as_array())
            assert total == pytest.approx(1.0, abs=1e-6)

    def test_all_weights_positive(self) -> None:
        for persona in [ANXIOUS_PERSONA, ADVENTUROUS_PERSONA, CONSCIENTIOUS_PERSONA, BALANCED_PERSONA]:
            weights = derive_weights(persona)
            assert all(w > 0 for w in weights.as_array())

    def test_anxious_prioritizes_time(self) -> None:
        weights = derive_weights(ANXIOUS_PERSONA)
        assert weights.w_time > weights.w_scenic
        assert weights.w_time > weights.w_carbon

    def test_adventurous_prioritizes_scenic(self) -> None:
        weights = derive_weights(ADVENTUROUS_PERSONA)
        assert weights.w_scenic > weights.w_elevation

    def test_conscientious_prioritizes_reliability(self) -> None:
        weights = derive_weights(CONSCIENTIOUS_PERSONA)
        assert weights.w_reliability > weights.w_scenic
        assert weights.w_reliability > weights.w_carbon

    def test_agreeable_prioritizes_carbon(self) -> None:
        weights = derive_weights(AGREEABLE_PERSONA)
        assert weights.w_carbon > derive_weights(ANXIOUS_PERSONA).w_carbon

    def test_different_personas_produce_different_weights(self) -> None:
        w1 = derive_weights(ANXIOUS_PERSONA)
        w2 = derive_weights(ADVENTUROUS_PERSONA)
        diff = np.abs(w1.as_array() - w2.as_array())
        assert diff.max() > 0.05

    def test_extreme_persona_all_zero(self) -> None:
        p = PersonaProfile(0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        weights = derive_weights(p)
        assert sum(weights.as_array()) == pytest.approx(1.0, abs=1e-6)

    def test_extreme_persona_all_one(self) -> None:
        p = PersonaProfile(1.0, 1.0, 1.0, 1.0, 1.0, 1.0)
        weights = derive_weights(p)
        assert sum(weights.as_array()) == pytest.approx(1.0, abs=1e-6)

    def test_sensation_seeker_reduces_elevation_cost(self) -> None:
        low_ss = PersonaProfile(0.5, 0.5, 0.5, 0.5, 0.5, 0.1)
        high_ss = PersonaProfile(0.5, 0.5, 0.5, 0.5, 0.5, 0.9)
        assert derive_weights(high_ss).w_elevation < derive_weights(low_ss).w_elevation

    def test_neurotic_increases_crowding_weight(self) -> None:
        low_n = PersonaProfile(0.5, 0.5, 0.5, 0.5, 0.1, 0.5)
        high_n = PersonaProfile(0.5, 0.5, 0.5, 0.5, 0.9, 0.5)
        assert derive_weights(high_n).w_crowding > derive_weights(low_n).w_crowding

    def test_custom_config(self) -> None:
        custom = WeightConfig(
            beta_0=np.ones(8) / 8,
            gamma=np.zeros((8, 6)),
            source="test",
        )
        weights = derive_weights(BALANCED_PERSONA, config=custom)
        assert weights.w_time == pytest.approx(0.125, abs=1e-4)


class TestMobilityWeights:
    def test_valid_creation(self) -> None:
        w = MobilityWeights(0.2, 0.15, 0.1, 0.15, 0.1, 0.1, 0.1, 0.1)
        assert w.w_time == 0.2

    def test_weights_must_sum_to_one(self) -> None:
        with pytest.raises(ValueError, match=r"sum to 1\.0"):
            MobilityWeights(0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5)

    def test_negative_weight_raises(self) -> None:
        with pytest.raises(ValueError, match="non-negative"):
            MobilityWeights(-0.1, 0.3, 0.1, 0.15, 0.15, 0.1, 0.1, 0.1)

    def test_as_array_length(self) -> None:
        w = MobilityWeights(0.2, 0.15, 0.1, 0.15, 0.1, 0.1, 0.1, 0.1)
        assert len(w.as_array()) == 8


class TestWeightConfig:
    def test_valid_creation(self) -> None:
        config = WeightConfig(
            beta_0=np.ones(8) / 8,
            gamma=np.zeros((8, 6)),
        )
        assert config.source == "literature"

    def test_invalid_beta_shape_raises(self) -> None:
        with pytest.raises(ValueError, match="beta_0"):
            WeightConfig(beta_0=np.ones(5), gamma=np.zeros((8, 6)))

    def test_invalid_gamma_shape_raises(self) -> None:
        with pytest.raises(ValueError, match="gamma"):
            WeightConfig(beta_0=np.ones(8), gamma=np.zeros((5, 5)))

    def test_json_round_trip(self) -> None:
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            path = Path(f.name)
        try:
            DEFAULT_CONFIG.to_json(path)
            loaded = WeightConfig.from_json(path)
            np.testing.assert_array_almost_equal(loaded.beta_0, DEFAULT_CONFIG.beta_0)
            np.testing.assert_array_almost_equal(loaded.gamma, DEFAULT_CONFIG.gamma)
        finally:
            path.unlink()

    def test_default_config_dimensions(self) -> None:
        assert DEFAULT_CONFIG.beta_0.shape == (8,)
        assert DEFAULT_CONFIG.gamma.shape == (8, 6)


class TestGenerateSyntheticPersonas:
    def test_generates_correct_count(self) -> None:
        personas = generate_synthetic_personas(100, rng=np.random.default_rng(42))
        assert len(personas) == 100

    def test_all_values_in_range(self) -> None:
        personas = generate_synthetic_personas(1000, rng=np.random.default_rng(42))
        for p in personas:
            for name in ("openness", "conscientiousness", "extraversion",
                         "agreeableness", "neuroticism", "sensation_seeking"):
                assert 0.0 <= getattr(p, name) <= 1.0

    def test_reproducible_with_seed(self) -> None:
        p1 = generate_synthetic_personas(10, rng=np.random.default_rng(42))
        p2 = generate_synthetic_personas(10, rng=np.random.default_rng(42))
        for a, b in zip(p1, p2, strict=False):
            np.testing.assert_array_equal(a.vector, b.vector)

    def test_custom_norms(self) -> None:
        personas = generate_synthetic_personas(
            100,
            rng=np.random.default_rng(42),
            means=np.array([0.55, 0.60, 0.45, 0.60, 0.50, 0.45]),
            stds=np.array([0.12, 0.13, 0.14, 0.11, 0.15, 0.14]),
        )
        assert len(personas) == 100
