"""Unit tests for the persona model."""

from __future__ import annotations

import tempfile
from pathlib import Path

import numpy as np
import pytest

from src.core.persona import (
    _TRAIT_CORRELATIONS,
    DEFAULT_CONFIG,
    TURKISH_NORMS_MEANS,
    MobilityWeights,
    PersonaProfile,
    WeightConfig,
    _build_covariance,
    bootstrap_personas_from_field,
    derive_weights,
    generate_synthetic_personas,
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

    def test_cosine_similarity_identical(self, balanced_persona) -> None:
        assert balanced_persona.cosine_similarity(balanced_persona) == pytest.approx(1.0)

    def test_cosine_similarity_different(self, anxious_persona, adventurous_persona) -> None:
        sim = anxious_persona.cosine_similarity(adventurous_persona)
        assert 0.0 < sim < 1.0

    def test_frozen_immutable(self, balanced_persona) -> None:
        with pytest.raises(AttributeError):
            balanced_persona.openness = 0.9  # type: ignore[misc]


class TestDeriveWeights:
    def test_weights_sum_to_one(
        self,
        anxious_persona,
        adventurous_persona,
        conscientious_persona,
        balanced_persona,
    ) -> None:
        for persona in [
            anxious_persona,
            adventurous_persona,
            conscientious_persona,
            balanced_persona,
        ]:
            weights = derive_weights(persona)
            total = sum(weights.as_array())
            assert total == pytest.approx(1.0, abs=1e-6)

    def test_all_weights_positive(
        self,
        anxious_persona,
        adventurous_persona,
        conscientious_persona,
        balanced_persona,
    ) -> None:
        for persona in [
            anxious_persona,
            adventurous_persona,
            conscientious_persona,
            balanced_persona,
        ]:
            weights = derive_weights(persona)
            assert all(w > 0 for w in weights.as_array())

    def test_anxious_prioritizes_time(self, anxious_persona) -> None:
        weights = derive_weights(anxious_persona)
        assert weights.w_time > weights.w_scenic
        assert weights.w_time > weights.w_carbon

    def test_adventurous_prioritizes_scenic(self, adventurous_persona) -> None:
        weights = derive_weights(adventurous_persona)
        assert weights.w_scenic > weights.w_elevation

    def test_conscientious_prioritizes_reliability(self, conscientious_persona) -> None:
        weights = derive_weights(conscientious_persona)
        assert weights.w_reliability > weights.w_scenic
        assert weights.w_reliability > weights.w_carbon

    def test_agreeable_prioritizes_carbon(self, agreeable_persona, anxious_persona) -> None:
        weights = derive_weights(agreeable_persona)
        assert weights.w_carbon > derive_weights(anxious_persona).w_carbon

    def test_different_personas_produce_different_weights(
        self,
        anxious_persona,
        adventurous_persona,
    ) -> None:
        w1 = derive_weights(anxious_persona)
        w2 = derive_weights(adventurous_persona)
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

    def test_custom_config(self, balanced_persona) -> None:
        custom = WeightConfig(
            beta_0=np.ones(8) / 8,
            gamma=np.zeros((8, 6)),
            source="test",
        )
        weights = derive_weights(balanced_persona, config=custom)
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
            for name in (
                "openness",
                "conscientiousness",
                "extraversion",
                "agreeableness",
                "neuroticism",
                "sensation_seeking",
            ):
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


class TestTurkishNormsAndCorrelations:
    """Tests for V2: Turkish norms and trait correlations."""

    def test_turkish_norms_uses_correct_means(self) -> None:
        personas = generate_synthetic_personas(
            5000,
            rng=np.random.default_rng(42),
            norms="turkish",
        )
        vecs = np.array([p.vector for p in personas])
        # Sample means should be close to Turkish norms
        for i in range(6):
            assert vecs[:, i].mean() == pytest.approx(
                TURKISH_NORMS_MEANS[i],
                abs=0.03,
            )

    def test_western_norms_backward_compatible(self) -> None:
        p1 = generate_synthetic_personas(10, rng=np.random.default_rng(42))
        p2 = generate_synthetic_personas(
            10,
            rng=np.random.default_rng(42),
            norms="western",
        )
        for a, b in zip(p1, p2, strict=False):
            np.testing.assert_array_equal(a.vector, b.vector)

    def test_correlated_n_e_negative(self) -> None:
        """N and E should be negatively correlated (r ~ -0.35)."""
        personas = generate_synthetic_personas(
            10_000,
            rng=np.random.default_rng(42),
            norms="turkish",
        )
        vecs = np.array([p.vector for p in personas])
        r = np.corrcoef(vecs[:, 4], vecs[:, 2])[0, 1]  # N=4, E=2
        assert r < -0.10

    def test_correlated_a_c_positive(self) -> None:
        """A and C should be positively correlated (r ~ 0.25)."""
        personas = generate_synthetic_personas(
            10_000,
            rng=np.random.default_rng(42),
            norms="turkish",
        )
        vecs = np.array([p.vector for p in personas])
        r = np.corrcoef(vecs[:, 3], vecs[:, 1])[0, 1]  # A=3, C=1
        assert r > 0.10

    def test_correlated_o_ss_positive(self) -> None:
        """O and SS should be positively correlated (r ~ 0.30)."""
        personas = generate_synthetic_personas(
            10_000,
            rng=np.random.default_rng(42),
            norms="turkish",
        )
        vecs = np.array([p.vector for p in personas])
        r = np.corrcoef(vecs[:, 0], vecs[:, 5])[0, 1]  # O=0, SS=5
        assert r > 0.10

    def test_explicit_correlations_override(self) -> None:
        """Passing explicit correlations should work."""
        eye = np.eye(6)  # no correlations
        personas = generate_synthetic_personas(
            100,
            rng=np.random.default_rng(42),
            norms="turkish",
            correlations=eye,
        )
        assert len(personas) == 100

    def test_all_turkish_values_in_range(self) -> None:
        personas = generate_synthetic_personas(
            5000,
            rng=np.random.default_rng(42),
            norms="turkish",
        )
        for p in personas:
            for name in (
                "openness",
                "conscientiousness",
                "extraversion",
                "agreeableness",
                "neuroticism",
                "sensation_seeking",
            ):
                assert 0.0 <= getattr(p, name) <= 1.0

    def test_build_covariance_diagonal_when_no_correlations(self) -> None:
        stds = np.array([0.1, 0.2, 0.3, 0.1, 0.2, 0.1])
        cov = _build_covariance(stds, None)
        np.testing.assert_array_almost_equal(cov, np.diag(stds**2))

    def test_build_covariance_with_correlations_symmetric(self) -> None:
        stds = TURKISH_NORMS_MEANS  # reuse as stds for shape
        cov = _build_covariance(stds, _TRAIT_CORRELATIONS)
        np.testing.assert_array_almost_equal(cov, cov.T)

    def test_trait_correlations_symmetric(self) -> None:
        np.testing.assert_array_almost_equal(
            _TRAIT_CORRELATIONS,
            _TRAIT_CORRELATIONS.T,
        )

    def test_trait_correlations_diagonal_ones(self) -> None:
        np.testing.assert_array_almost_equal(
            np.diag(_TRAIT_CORRELATIONS),
            np.ones(6),
        )


class TestBootstrapFromField:
    """Tests for bootstrapping personas from real field data."""

    def test_bootstrap_returns_correct_count(self, tmp_path: Path) -> None:
        csv = tmp_path / "participants.csv"
        csv.write_text(
            "participant_id,ab_group,archetype,e,a,c,n,o,ss\n"
            "p1,persona,Explorer,0.5,0.6,0.7,0.3,0.8,0.7\n"
            "p2,control,Anxious Walker,0.3,0.7,0.5,0.8,0.4,0.2\n"
        )
        personas = bootstrap_personas_from_field(
            50,
            field_data_path=csv,
            rng=np.random.default_rng(42),
        )
        assert len(personas) == 50

    def test_bootstrap_values_in_range(self, tmp_path: Path) -> None:
        csv = tmp_path / "participants.csv"
        csv.write_text(
            "participant_id,ab_group,archetype,e,a,c,n,o,ss\n"
            "p1,persona,Explorer,0.5,0.6,0.7,0.3,0.8,0.7\n"
            "p2,control,Anxious Walker,0.3,0.7,0.5,0.8,0.4,0.2\n"
            "p3,persona,Eco-Conscious,0.6,0.8,0.6,0.4,0.6,0.4\n"
        )
        personas = bootstrap_personas_from_field(
            100,
            field_data_path=csv,
            rng=np.random.default_rng(42),
        )
        for p in personas:
            for name in (
                "openness",
                "conscientiousness",
                "extraversion",
                "agreeableness",
                "neuroticism",
                "sensation_seeking",
            ):
                assert 0.0 <= getattr(p, name) <= 1.0

    def test_bootstrap_no_noise(self, tmp_path: Path) -> None:
        csv = tmp_path / "participants.csv"
        csv.write_text(
            "participant_id,ab_group,archetype,e,a,c,n,o,ss\n"
            "p1,persona,Explorer,0.5,0.6,0.7,0.3,0.8,0.7\n"
        )
        personas = bootstrap_personas_from_field(
            10,
            field_data_path=csv,
            rng=np.random.default_rng(42),
            noise_sigma=0.0,
        )
        # All should be identical (only 1 source row, no noise)
        for p in personas:
            assert p.openness == pytest.approx(0.8)
            assert p.extraversion == pytest.approx(0.5)
