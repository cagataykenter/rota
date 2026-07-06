"""Tests for TIPI-TR survey instrument and scoring logic."""

from __future__ import annotations

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from src.core.persona import MobilityWeights, PersonaProfile
from src.core.survey import (
    LIKERT_MAX,
    LIKERT_MIN,
    MOBILITY_ITEM_COUNT,
    TIPI_ITEM_COUNT,
    TIPI_TR_ITEMS,
    TOTAL_ITEM_COUNT,
    SurveyResponse,
    SurveyResult,
    _reverse_score,
    score_mobility_items,
    score_tipi_tr,
    survey_to_persona,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

likert = st.integers(min_value=LIKERT_MIN, max_value=LIKERT_MAX)
tipi_responses = st.tuples(*[likert] * TIPI_ITEM_COUNT)
mobility_responses = st.tuples(*[likert] * MOBILITY_ITEM_COUNT)
full_responses = st.tuples(*[likert] * TOTAL_ITEM_COUNT)


# ---------------------------------------------------------------------------
# Reverse scoring
# ---------------------------------------------------------------------------


class TestReverseScore:
    def test_reverse_min_gives_max(self) -> None:
        assert _reverse_score(LIKERT_MIN) == LIKERT_MAX

    def test_reverse_max_gives_min(self) -> None:
        assert _reverse_score(LIKERT_MAX) == LIKERT_MIN

    def test_reverse_midpoint_unchanged(self) -> None:
        mid = (LIKERT_MIN + LIKERT_MAX) // 2
        assert _reverse_score(mid) == mid

    @given(likert)
    def test_reverse_is_involutory(self, val: int) -> None:
        assert _reverse_score(_reverse_score(val)) == val


# ---------------------------------------------------------------------------
# SurveyResponse validation
# ---------------------------------------------------------------------------


class TestSurveyResponse:
    def test_valid_response(self) -> None:
        resp = SurveyResponse(tuple([4] * TOTAL_ITEM_COUNT))
        assert len(resp.responses) == TOTAL_ITEM_COUNT

    def test_wrong_count_raises(self) -> None:
        with pytest.raises(ValueError, match="Expected 15"):
            SurveyResponse(tuple([4] * 10))

    def test_below_range_raises(self) -> None:
        bad = [4] * TOTAL_ITEM_COUNT
        bad[0] = 0
        with pytest.raises(ValueError, match="not in"):
            SurveyResponse(tuple(bad))

    def test_above_range_raises(self) -> None:
        bad = [4] * TOTAL_ITEM_COUNT
        bad[5] = 8
        with pytest.raises(ValueError, match="not in"):
            SurveyResponse(tuple(bad))

    def test_tipi_responses_slice(self) -> None:
        vals = tuple(range(1, TOTAL_ITEM_COUNT + 1))
        # values 1..7 for first 7, but 8+ would fail validation
        vals = tuple([i % LIKERT_MAX + 1 for i in range(TOTAL_ITEM_COUNT)])
        resp = SurveyResponse(vals)
        assert len(resp.tipi_responses) == TIPI_ITEM_COUNT
        assert len(resp.mobility_responses) == MOBILITY_ITEM_COUNT

    def test_mobility_responses_slice(self) -> None:
        vals = tuple([4] * TOTAL_ITEM_COUNT)
        resp = SurveyResponse(vals)
        assert resp.mobility_responses == tuple([4] * MOBILITY_ITEM_COUNT)


# ---------------------------------------------------------------------------
# TIPI-TR scoring
# ---------------------------------------------------------------------------


class TestScoreTIPITR:
    def test_all_midpoint_gives_half(self) -> None:
        mid = (LIKERT_MIN + LIKERT_MAX) // 2  # 4
        scores = score_tipi_tr(tuple([mid] * TIPI_ITEM_COUNT))
        for trait, val in scores.items():
            assert val == pytest.approx(0.5, abs=0.01), f"{trait} should be ~0.5"

    def test_all_max_gives_mixed(self) -> None:
        """All 7s: direct items → 7, reversed items → 1. Average = 4 → 0.5."""
        scores = score_tipi_tr(tuple([LIKERT_MAX] * TIPI_ITEM_COUNT))
        for trait, val in scores.items():
            assert val == pytest.approx(0.5, abs=0.01), f"{trait}: {val}"

    def test_all_min_gives_mixed(self) -> None:
        """All 1s: direct items → 1, reversed items → 7. Average = 4 → 0.5."""
        scores = score_tipi_tr(tuple([LIKERT_MIN] * TIPI_ITEM_COUNT))
        for trait, val in scores.items():
            assert val == pytest.approx(0.5, abs=0.01), f"{trait}: {val}"

    def test_high_extraversion(self) -> None:
        """Item 1 = 7 (direct), Item 6 = 1 (reversed → 7). E = (7+7)/2 = 7 → 1.0."""
        resp = [4] * TIPI_ITEM_COUNT
        resp[0] = 7  # item 1: extraversion, direct
        resp[5] = 1  # item 6: extraversion, reversed
        scores = score_tipi_tr(tuple(resp))
        assert scores["extraversion"] == pytest.approx(1.0)

    def test_low_extraversion(self) -> None:
        """Item 1 = 1 (direct), Item 6 = 7 (reversed → 1). E = (1+1)/2 = 1 → 0.0."""
        resp = [4] * TIPI_ITEM_COUNT
        resp[0] = 1  # item 1: extraversion, direct
        resp[5] = 7  # item 6: extraversion, reversed
        scores = score_tipi_tr(tuple(resp))
        assert scores["extraversion"] == pytest.approx(0.0)

    def test_high_neuroticism(self) -> None:
        """Item 4 = 7 (direct), Item 9 = 1 (reversed → 7). N = (7+7)/2 = 7 → 1.0."""
        resp = [4] * TIPI_ITEM_COUNT
        resp[3] = 7  # item 4: neuroticism, direct
        resp[8] = 1  # item 9: neuroticism, reversed
        scores = score_tipi_tr(tuple(resp))
        assert scores["neuroticism"] == pytest.approx(1.0)

    def test_low_neuroticism(self) -> None:
        """Item 4 = 1 (direct), Item 9 = 7 (reversed → 1). N = (1+1)/2 = 1 → 0.0."""
        resp = [4] * TIPI_ITEM_COUNT
        resp[3] = 1  # item 4: neuroticism, direct
        resp[8] = 7  # item 9: neuroticism, reversed
        scores = score_tipi_tr(tuple(resp))
        assert scores["neuroticism"] == pytest.approx(0.0)

    def test_returns_all_five_traits(self) -> None:
        scores = score_tipi_tr(tuple([4] * TIPI_ITEM_COUNT))
        expected_keys = {
            "openness",
            "conscientiousness",
            "extraversion",
            "agreeableness",
            "neuroticism",
        }
        assert set(scores.keys()) == expected_keys

    def test_wrong_count_raises(self) -> None:
        with pytest.raises(ValueError, match="Expected 10"):
            score_tipi_tr(tuple([4] * 5))

    @given(tipi_responses)
    def test_scores_in_unit_range(self, resp: tuple[int, ...]) -> None:
        scores = score_tipi_tr(resp)
        for trait, val in scores.items():
            assert 0.0 <= val <= 1.0, f"{trait} = {val} out of [0, 1]"

    def test_each_trait_has_two_items(self) -> None:
        """Verify TIPI-TR item structure: 2 items per trait, one reversed."""
        trait_items: dict[str, list] = {}
        for item in TIPI_TR_ITEMS:
            trait_items.setdefault(item.trait, []).append(item)

        for trait, items in trait_items.items():
            assert len(items) == 2, f"{trait} has {len(items)} items, expected 2"
            reversed_count = sum(1 for i in items if i.reversed)
            assert reversed_count == 1, f"{trait}: expected 1 reversed item"


# ---------------------------------------------------------------------------
# Mobility item scoring
# ---------------------------------------------------------------------------


class TestScoreMobilityItems:
    def test_all_midpoint(self) -> None:
        scores = score_mobility_items(tuple([4] * MOBILITY_ITEM_COUNT))
        assert scores["sensation_seeking"] == pytest.approx(0.5)
        assert scores["time_priority"] == pytest.approx(0.5)

    def test_max_sensation_seeking(self) -> None:
        """Items 11 and 15 (indices 0 and 4) at max → SS = 1.0."""
        resp = [4] * MOBILITY_ITEM_COUNT
        resp[0] = 7  # item 11
        resp[4] = 7  # item 15
        scores = score_mobility_items(tuple(resp))
        assert scores["sensation_seeking"] == pytest.approx(1.0)

    def test_min_sensation_seeking(self) -> None:
        resp = [4] * MOBILITY_ITEM_COUNT
        resp[0] = 1  # item 11
        resp[4] = 1  # item 15
        scores = score_mobility_items(tuple(resp))
        assert scores["sensation_seeking"] == pytest.approx(0.0)

    def test_returns_four_keys(self) -> None:
        scores = score_mobility_items(tuple([4] * MOBILITY_ITEM_COUNT))
        expected = {"sensation_seeking", "time_priority", "elevation_avoidance", "crowd_tolerance"}
        assert set(scores.keys()) == expected

    def test_wrong_count_raises(self) -> None:
        with pytest.raises(ValueError, match="Expected 5"):
            score_mobility_items(tuple([4] * 3))

    @given(mobility_responses)
    def test_scores_in_unit_range(self, resp: tuple[int, ...]) -> None:
        scores = score_mobility_items(resp)
        for key, val in scores.items():
            assert 0.0 <= val <= 1.0, f"{key} = {val} out of [0, 1]"


# ---------------------------------------------------------------------------
# Full pipeline: survey → persona → weights
# ---------------------------------------------------------------------------


class TestSurveyToPersona:
    def test_midpoint_survey(self) -> None:
        survey = SurveyResponse(tuple([4] * TOTAL_ITEM_COUNT))
        result = survey_to_persona(survey)

        assert isinstance(result, SurveyResult)
        assert isinstance(result.persona, PersonaProfile)
        assert isinstance(result.weights, MobilityWeights)

    def test_persona_traits_match_ocean_scores(self) -> None:
        survey = SurveyResponse(tuple([4] * TOTAL_ITEM_COUNT))
        result = survey_to_persona(survey)

        assert result.persona.openness == pytest.approx(result.ocean_scores["openness"])
        assert result.persona.neuroticism == pytest.approx(result.ocean_scores["neuroticism"])

    def test_persona_ss_matches_mobility_scores(self) -> None:
        survey = SurveyResponse(tuple([4] * TOTAL_ITEM_COUNT))
        result = survey_to_persona(survey)

        assert result.persona.sensation_seeking == pytest.approx(
            result.mobility_scores["sensation_seeking"]
        )

    def test_weights_sum_to_one(self) -> None:
        survey = SurveyResponse(tuple([4] * TOTAL_ITEM_COUNT))
        result = survey_to_persona(survey)

        total = result.weights.as_array().sum()
        assert total == pytest.approx(1.0)

    def test_extreme_neurotic_persona_prefers_time_and_safety(self) -> None:
        """High N → higher weight on time, lighting, crowding, weather."""
        resp = [4] * TOTAL_ITEM_COUNT
        resp[3] = 7  # item 4: neuroticism direct → high
        resp[8] = 1  # item 9: neuroticism reversed → high (R=7)
        survey = SurveyResponse(tuple(resp))
        result = survey_to_persona(survey)

        # Neurotic persona should weight time more heavily
        assert result.weights.w_time > 0.15

    @given(full_responses)
    @settings(max_examples=50)
    def test_pipeline_always_produces_valid_output(self, resp: tuple[int, ...]) -> None:
        survey = SurveyResponse(resp)
        result = survey_to_persona(survey)

        # Persona traits in [0, 1]
        for trait in [
            "openness",
            "conscientiousness",
            "extraversion",
            "agreeableness",
            "neuroticism",
            "sensation_seeking",
        ]:
            val = getattr(result.persona, trait)
            assert 0.0 <= val <= 1.0, f"{trait} = {val}"

        # Weights sum to 1
        total = result.weights.as_array().sum()
        assert total == pytest.approx(1.0, abs=1e-6)

        # All weights non-negative
        assert all(w >= 0 for w in result.weights.as_array())
