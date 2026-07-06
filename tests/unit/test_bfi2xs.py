"""Tests for BFI-2-XS survey instrument and scoring logic."""

from __future__ import annotations

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from src.core.bfi2xs import (
    BFI2XS_ITEM_COUNT,
    BFI2XS_ITEMS,
    BFI2XS_ITEMS_PER_TRAIT,
    BFI2XS_LIKERT_MAX,
    BFI2XS_LIKERT_MIN,
    BFI2XS_MOBILITY_ITEM_COUNT,
    BFI2XS_TOTAL_ITEM_COUNT,
    BFI2XSResponse,
    BFI2XSResult,
    _reverse_score_5pt,
    bfi2xs_to_persona,
    score_bfi2xs,
    score_bfi2xs_mobility,
)
from src.core.persona import MobilityWeights, PersonaProfile

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

likert5 = st.integers(min_value=BFI2XS_LIKERT_MIN, max_value=BFI2XS_LIKERT_MAX)
bfi_responses = st.tuples(*[likert5] * BFI2XS_ITEM_COUNT)
mobility_responses = st.tuples(*[likert5] * BFI2XS_MOBILITY_ITEM_COUNT)
full_responses = st.tuples(*[likert5] * BFI2XS_TOTAL_ITEM_COUNT)


# ---------------------------------------------------------------------------
# Reverse scoring (5-point)
# ---------------------------------------------------------------------------


class TestReverseScore5pt:
    def test_reverse_min_gives_max(self) -> None:
        assert _reverse_score_5pt(BFI2XS_LIKERT_MIN) == BFI2XS_LIKERT_MAX

    def test_reverse_max_gives_min(self) -> None:
        assert _reverse_score_5pt(BFI2XS_LIKERT_MAX) == BFI2XS_LIKERT_MIN

    def test_reverse_midpoint_unchanged(self) -> None:
        assert _reverse_score_5pt(3) == 3

    @given(likert5)
    def test_reverse_is_involutory(self, val: int) -> None:
        assert _reverse_score_5pt(_reverse_score_5pt(val)) == val


# ---------------------------------------------------------------------------
# BFI2XSResponse validation
# ---------------------------------------------------------------------------


class TestBFI2XSResponse:
    def test_valid_response(self) -> None:
        resp = BFI2XSResponse(tuple([3] * BFI2XS_TOTAL_ITEM_COUNT))
        assert len(resp.responses) == BFI2XS_TOTAL_ITEM_COUNT

    def test_wrong_count_raises(self) -> None:
        with pytest.raises(ValueError, match="Expected 20"):
            BFI2XSResponse(tuple([3] * 15))

    def test_below_range_raises(self) -> None:
        bad = [3] * BFI2XS_TOTAL_ITEM_COUNT
        bad[0] = 0
        with pytest.raises(ValueError, match="not in"):
            BFI2XSResponse(tuple(bad))

    def test_above_range_raises(self) -> None:
        bad = [3] * BFI2XS_TOTAL_ITEM_COUNT
        bad[5] = 6
        with pytest.raises(ValueError, match="not in"):
            BFI2XSResponse(tuple(bad))

    def test_bfi2xs_responses_slice(self) -> None:
        vals = tuple([3] * BFI2XS_TOTAL_ITEM_COUNT)
        resp = BFI2XSResponse(vals)
        assert len(resp.bfi2xs_responses) == BFI2XS_ITEM_COUNT
        assert len(resp.mobility_responses) == BFI2XS_MOBILITY_ITEM_COUNT


# ---------------------------------------------------------------------------
# BFI-2-XS scoring
# ---------------------------------------------------------------------------


class TestScoreBFI2XS:
    def test_all_midpoint_gives_half(self) -> None:
        scores = score_bfi2xs(tuple([3] * BFI2XS_ITEM_COUNT))
        for trait, val in scores.items():
            assert val == pytest.approx(0.5, abs=0.01), f"{trait} should be ~0.5"

    def test_all_max_gives_mixed(self) -> None:
        """All 5s: direct items -> 5, reversed items -> 1. Not all 1.0."""
        scores = score_bfi2xs(tuple([BFI2XS_LIKERT_MAX] * BFI2XS_ITEM_COUNT))
        # Each trait has at least 1 reversed item, so average won't be max
        for trait, val in scores.items():
            assert 0.0 <= val <= 1.0, f"{trait}: {val}"

    def test_all_min_gives_mixed(self) -> None:
        """All 1s: direct items -> 1, reversed items -> 5. Not all 0.0."""
        scores = score_bfi2xs(tuple([BFI2XS_LIKERT_MIN] * BFI2XS_ITEM_COUNT))
        for trait, val in scores.items():
            assert 0.0 <= val <= 1.0, f"{trait}: {val}"

    def test_high_extraversion(self) -> None:
        """Item 1=1 (R->5), Item 6=5 (direct), Item 11=5 (direct).
        E = (5+5+5)/3 = 5.0 -> 1.0."""
        resp = [3] * BFI2XS_ITEM_COUNT
        resp[0] = 1  # item 1: extraversion, reversed -> 5
        resp[5] = 5  # item 6: extraversion, direct
        resp[10] = 5  # item 11: extraversion, direct
        scores = score_bfi2xs(tuple(resp))
        assert scores["extraversion"] == pytest.approx(1.0)

    def test_low_extraversion(self) -> None:
        """Item 1=5 (R->1), Item 6=1 (direct), Item 11=1 (direct).
        E = (1+1+1)/3 = 1.0 -> 0.0."""
        resp = [3] * BFI2XS_ITEM_COUNT
        resp[0] = 5  # item 1: extraversion, reversed -> 1
        resp[5] = 1  # item 6: extraversion, direct
        resp[10] = 1  # item 11: extraversion, direct
        scores = score_bfi2xs(tuple(resp))
        assert scores["extraversion"] == pytest.approx(0.0)

    def test_high_neuroticism(self) -> None:
        """Item 4=5 (direct), Item 9=5 (direct), Item 14=1 (R->5).
        N = (5+5+5)/3 = 5.0 -> 1.0."""
        resp = [3] * BFI2XS_ITEM_COUNT
        resp[3] = 5  # item 4: neuroticism, direct
        resp[8] = 5  # item 9: neuroticism, direct
        resp[13] = 1  # item 14: neuroticism, reversed -> 5
        scores = score_bfi2xs(tuple(resp))
        assert scores["neuroticism"] == pytest.approx(1.0)

    def test_low_neuroticism(self) -> None:
        """Item 4=1 (direct), Item 9=1 (direct), Item 14=5 (R->1).
        N = (1+1+1)/3 = 1.0 -> 0.0."""
        resp = [3] * BFI2XS_ITEM_COUNT
        resp[3] = 1  # item 4: neuroticism, direct
        resp[8] = 1  # item 9: neuroticism, direct
        resp[13] = 5  # item 14: neuroticism, reversed -> 1
        scores = score_bfi2xs(tuple(resp))
        assert scores["neuroticism"] == pytest.approx(0.0)

    def test_high_conscientiousness(self) -> None:
        """Item 3=1 (R->5), Item 8=1 (R->5), Item 13=5 (direct).
        C = (5+5+5)/3 = 5.0 -> 1.0."""
        resp = [3] * BFI2XS_ITEM_COUNT
        resp[2] = 1  # item 3: conscientiousness, reversed -> 5
        resp[7] = 1  # item 8: conscientiousness, reversed -> 5
        resp[12] = 5  # item 13: conscientiousness, direct
        scores = score_bfi2xs(tuple(resp))
        assert scores["conscientiousness"] == pytest.approx(1.0)

    def test_high_agreeableness(self) -> None:
        """Item 2=5 (direct), Item 7=1 (R->5), Item 12=5 (direct).
        A = (5+5+5)/3 = 5.0 -> 1.0."""
        resp = [3] * BFI2XS_ITEM_COUNT
        resp[1] = 5  # item 2: agreeableness, direct
        resp[6] = 1  # item 7: agreeableness, reversed -> 5
        resp[11] = 5  # item 12: agreeableness, direct
        scores = score_bfi2xs(tuple(resp))
        assert scores["agreeableness"] == pytest.approx(1.0)

    def test_high_openness(self) -> None:
        """Item 5=5 (direct), Item 10=1 (R->5), Item 15=5 (direct).
        O = (5+5+5)/3 = 5.0 -> 1.0."""
        resp = [3] * BFI2XS_ITEM_COUNT
        resp[4] = 5  # item 5: openness, direct
        resp[9] = 1  # item 10: openness, reversed -> 5
        resp[14] = 5  # item 15: openness, direct
        scores = score_bfi2xs(tuple(resp))
        assert scores["openness"] == pytest.approx(1.0)

    def test_returns_all_five_traits(self) -> None:
        scores = score_bfi2xs(tuple([3] * BFI2XS_ITEM_COUNT))
        expected = {
            "openness",
            "conscientiousness",
            "extraversion",
            "agreeableness",
            "neuroticism",
        }
        assert set(scores.keys()) == expected

    def test_wrong_count_raises(self) -> None:
        with pytest.raises(ValueError, match="Expected 15"):
            score_bfi2xs(tuple([3] * 10))

    @given(bfi_responses)
    def test_scores_in_unit_range(self, resp: tuple[int, ...]) -> None:
        scores = score_bfi2xs(resp)
        for trait, val in scores.items():
            assert 0.0 <= val <= 1.0, f"{trait} = {val} out of [0, 1]"

    def test_each_trait_has_three_items(self) -> None:
        """Verify BFI-2-XS structure: 3 items per trait, at least 1 reversed."""
        trait_items: dict[str, list] = {}
        for item in BFI2XS_ITEMS:
            trait_items.setdefault(item.trait, []).append(item)

        for trait, items in trait_items.items():
            assert len(items) == BFI2XS_ITEMS_PER_TRAIT, (
                f"{trait} has {len(items)} items, expected {BFI2XS_ITEMS_PER_TRAIT}"
            )
            reversed_count = sum(1 for i in items if i.reversed)
            assert reversed_count >= 1, f"{trait}: expected at least 1 reversed item"


# ---------------------------------------------------------------------------
# Mobility item scoring (5-point)
# ---------------------------------------------------------------------------


class TestScoreBFI2XSMobility:
    def test_all_midpoint(self) -> None:
        scores = score_bfi2xs_mobility(tuple([3] * BFI2XS_MOBILITY_ITEM_COUNT))
        assert scores["sensation_seeking"] == pytest.approx(0.5)
        assert scores["time_priority"] == pytest.approx(0.5)

    def test_max_sensation_seeking(self) -> None:
        """Items 16 and 20 at max -> SS = 1.0."""
        resp = [3] * BFI2XS_MOBILITY_ITEM_COUNT
        resp[0] = 5  # item 16
        resp[4] = 5  # item 20
        scores = score_bfi2xs_mobility(tuple(resp))
        assert scores["sensation_seeking"] == pytest.approx(1.0)

    def test_min_sensation_seeking(self) -> None:
        resp = [3] * BFI2XS_MOBILITY_ITEM_COUNT
        resp[0] = 1  # item 16
        resp[4] = 1  # item 20
        scores = score_bfi2xs_mobility(tuple(resp))
        assert scores["sensation_seeking"] == pytest.approx(0.0)

    def test_returns_four_keys(self) -> None:
        scores = score_bfi2xs_mobility(tuple([3] * BFI2XS_MOBILITY_ITEM_COUNT))
        expected = {
            "sensation_seeking",
            "time_priority",
            "elevation_avoidance",
            "crowd_tolerance",
        }
        assert set(scores.keys()) == expected

    def test_wrong_count_raises(self) -> None:
        with pytest.raises(ValueError, match="Expected 5"):
            score_bfi2xs_mobility(tuple([3] * 3))

    @given(mobility_responses)
    def test_scores_in_unit_range(self, resp: tuple[int, ...]) -> None:
        scores = score_bfi2xs_mobility(resp)
        for key, val in scores.items():
            assert 0.0 <= val <= 1.0, f"{key} = {val} out of [0, 1]"


# ---------------------------------------------------------------------------
# Full pipeline: BFI-2-XS survey -> persona -> weights
# ---------------------------------------------------------------------------


class TestBFI2XSToPersona:
    def test_midpoint_survey(self) -> None:
        survey = BFI2XSResponse(tuple([3] * BFI2XS_TOTAL_ITEM_COUNT))
        result = bfi2xs_to_persona(survey)

        assert isinstance(result, BFI2XSResult)
        assert isinstance(result.persona, PersonaProfile)
        assert isinstance(result.weights, MobilityWeights)

    def test_persona_traits_match_ocean_scores(self) -> None:
        survey = BFI2XSResponse(tuple([3] * BFI2XS_TOTAL_ITEM_COUNT))
        result = bfi2xs_to_persona(survey)

        assert result.persona.openness == pytest.approx(result.ocean_scores["openness"])
        assert result.persona.neuroticism == pytest.approx(result.ocean_scores["neuroticism"])

    def test_persona_ss_matches_mobility_scores(self) -> None:
        survey = BFI2XSResponse(tuple([3] * BFI2XS_TOTAL_ITEM_COUNT))
        result = bfi2xs_to_persona(survey)

        assert result.persona.sensation_seeking == pytest.approx(
            result.mobility_scores["sensation_seeking"]
        )

    def test_weights_sum_to_one(self) -> None:
        survey = BFI2XSResponse(tuple([3] * BFI2XS_TOTAL_ITEM_COUNT))
        result = bfi2xs_to_persona(survey)

        total = result.weights.as_array().sum()
        assert total == pytest.approx(1.0)

    def test_extreme_neurotic_prefers_time_and_safety(self) -> None:
        """High N -> higher weight on time, lighting, crowding, weather."""
        resp = [3] * BFI2XS_TOTAL_ITEM_COUNT
        resp[3] = 5  # item 4: neuroticism direct -> high
        resp[8] = 5  # item 9: neuroticism direct -> high
        resp[13] = 1  # item 14: neuroticism reversed -> high (R=5)
        survey = BFI2XSResponse(tuple(resp))
        result = bfi2xs_to_persona(survey)

        assert result.weights.w_time > 0.15

    @given(full_responses)
    @settings(max_examples=50)
    def test_pipeline_always_produces_valid_output(self, resp: tuple[int, ...]) -> None:
        survey = BFI2XSResponse(resp)
        result = bfi2xs_to_persona(survey)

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
