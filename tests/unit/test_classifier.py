"""Tests for K-means persona classifier."""

from __future__ import annotations

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from src.core.classifier import (
    DEFAULT_ARCHETYPES,
    NUM_ARCHETYPES,
    Archetype,
    ClassificationResult,
    PersonaClassifier,
    _distance_to_confidence,
)
from src.core.persona import NUM_TRAITS, PersonaProfile, generate_synthetic_personas


# ---------------------------------------------------------------------------
# Archetype definitions
# ---------------------------------------------------------------------------

class TestArchetypes:
    def test_five_default_archetypes(self) -> None:
        assert len(DEFAULT_ARCHETYPES) == NUM_ARCHETYPES

    def test_all_centroids_correct_shape(self) -> None:
        for arch in DEFAULT_ARCHETYPES:
            assert arch.centroid.shape == (NUM_TRAITS,)

    def test_all_centroids_in_unit_range(self) -> None:
        for arch in DEFAULT_ARCHETYPES:
            assert np.all(arch.centroid >= 0.0)
            assert np.all(arch.centroid <= 1.0)

    def test_unique_names(self) -> None:
        names = [a.name for a in DEFAULT_ARCHETYPES]
        assert len(names) == len(set(names))

    def test_distance_to_identical_is_zero(self) -> None:
        arch = DEFAULT_ARCHETYPES[0]
        persona = PersonaProfile.from_vector(arch.centroid)
        assert arch.distance(persona) == pytest.approx(0.0, abs=1e-10)

    def test_distance_positive_for_different(self) -> None:
        arch = DEFAULT_ARCHETYPES[0]
        persona = PersonaProfile(0.5, 0.5, 0.5, 0.5, 0.5, 0.5)
        assert arch.distance(persona) > 0


# ---------------------------------------------------------------------------
# Default classifier (centroid-based)
# ---------------------------------------------------------------------------

class TestDefaultClassifier:
    def setup_method(self) -> None:
        self.clf = PersonaClassifier.default()

    def test_classifies_efficient_commuter(self) -> None:
        # High C, low O → should match Efficient Commuter
        persona = PersonaProfile(0.30, 0.85, 0.45, 0.55, 0.50, 0.25)
        result = self.clf.classify(persona)
        assert result.archetype.name == "The Efficient Commuter"

    def test_classifies_explorer(self) -> None:
        # High O, high SS → should match Explorer
        persona = PersonaProfile(0.85, 0.35, 0.60, 0.50, 0.30, 0.85)
        result = self.clf.classify(persona)
        assert result.archetype.name == "The Explorer"

    def test_classifies_anxious_walker(self) -> None:
        # High N, low SS → should match Anxious Walker
        persona = PersonaProfile(0.40, 0.55, 0.25, 0.55, 0.85, 0.15)
        result = self.clf.classify(persona)
        assert result.archetype.name == "The Anxious Walker"

    def test_classifies_social_navigator(self) -> None:
        # High E, high A → should match Social Navigator
        persona = PersonaProfile(0.55, 0.50, 0.85, 0.80, 0.30, 0.55)
        result = self.clf.classify(persona)
        assert result.archetype.name == "The Social Navigator"

    def test_result_has_all_fields(self) -> None:
        persona = PersonaProfile(0.5, 0.5, 0.5, 0.5, 0.5, 0.5)
        result = self.clf.classify(persona)
        assert isinstance(result, ClassificationResult)
        assert isinstance(result.archetype, Archetype)
        assert 0 <= result.cluster_id < NUM_ARCHETYPES
        assert result.distance >= 0.0
        assert 0.0 <= result.confidence <= 1.0

    def test_classify_batch(self) -> None:
        personas = generate_synthetic_personas(20, rng=np.random.default_rng(42))
        results = self.clf.classify_batch(personas)
        assert len(results) == 20
        assert all(isinstance(r, ClassificationResult) for r in results)

    def test_centroid_persona_gets_highest_confidence(self) -> None:
        # Persona exactly at centroid should have distance ~0
        arch = DEFAULT_ARCHETYPES[1]  # Explorer
        persona = PersonaProfile.from_vector(arch.centroid)
        result = self.clf.classify(persona)
        assert result.distance == pytest.approx(0.0, abs=1e-10)
        assert result.confidence == pytest.approx(1.0, abs=1e-3)


# ---------------------------------------------------------------------------
# Fitted classifier (K-means)
# ---------------------------------------------------------------------------

class TestFittedClassifier:
    def test_fit_from_profiles(self) -> None:
        profiles = generate_synthetic_personas(200, rng=np.random.default_rng(42))
        clf = PersonaClassifier.fit_from_profiles(profiles)
        assert len(clf.archetypes) == NUM_ARCHETYPES

    def test_fitted_centroids_in_range(self) -> None:
        profiles = generate_synthetic_personas(200, rng=np.random.default_rng(42))
        clf = PersonaClassifier.fit_from_profiles(profiles)
        for arch in clf.archetypes:
            assert arch.centroid.shape == (NUM_TRAITS,)
            # Centroids should be within reasonable range (may exceed [0,1] slightly)
            assert np.all(arch.centroid >= -0.1)
            assert np.all(arch.centroid <= 1.1)

    def test_fitted_classification_is_consistent(self) -> None:
        profiles = generate_synthetic_personas(200, rng=np.random.default_rng(42))
        clf = PersonaClassifier.fit_from_profiles(profiles)
        persona = profiles[0]
        r1 = clf.classify(persona)
        r2 = clf.classify(persona)
        assert r1.cluster_id == r2.cluster_id

    def test_all_clusters_get_assigned(self) -> None:
        profiles = generate_synthetic_personas(500, rng=np.random.default_rng(42))
        clf = PersonaClassifier.fit_from_profiles(profiles)
        results = clf.classify_batch(profiles)
        assigned_clusters = {r.cluster_id for r in results}
        assert len(assigned_clusters) == NUM_ARCHETYPES

    def test_classification_under_one_second(self) -> None:
        """Single classification should be fast (<1s)."""
        import time

        profiles = generate_synthetic_personas(200, rng=np.random.default_rng(42))
        clf = PersonaClassifier.fit_from_profiles(profiles)
        persona = profiles[0]

        start = time.monotonic()
        clf.classify(persona)
        elapsed = time.monotonic() - start
        assert elapsed < 1.0


# ---------------------------------------------------------------------------
# Confidence function
# ---------------------------------------------------------------------------

class TestConfidence:
    def test_zero_distance_gives_max_confidence(self) -> None:
        assert _distance_to_confidence(0.0) == pytest.approx(1.0)

    def test_large_distance_gives_low_confidence(self) -> None:
        assert _distance_to_confidence(5.0) < 0.01

    def test_confidence_decreases_with_distance(self) -> None:
        c1 = _distance_to_confidence(0.1)
        c2 = _distance_to_confidence(0.5)
        c3 = _distance_to_confidence(1.0)
        assert c1 > c2 > c3

    @given(st.floats(min_value=0.0, max_value=10.0))
    def test_confidence_in_unit_range(self, dist: float) -> None:
        conf = _distance_to_confidence(dist)
        assert 0.0 <= conf <= 1.0
