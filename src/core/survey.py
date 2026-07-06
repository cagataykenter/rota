"""TIPI-TR survey instrument and scoring logic.

Implements the Ten-Item Personality Inventory, Turkish adaptation
(Atak, 2013) plus 5 mobility supplement items. Converts raw Likert
responses into a PersonaProfile (OCEAN + sensation_seeking) and
derived MobilityWeights.

References:
    - Gosling, S.D., Rentfrow, P.J., & Swann, W.B. (2003). TIPI original.
    - Atak, H. (2013). TIPI Turkish adaptation. Archives of Neuropsychiatry.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import NamedTuple

from src.core.persona import (
    MobilityWeights,
    PersonaProfile,
    WeightConfig,
    derive_weights,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

LIKERT_MIN = 1
LIKERT_MAX = 7
LIKERT_RANGE = LIKERT_MAX - LIKERT_MIN  # 6

TIPI_ITEM_COUNT = 10
MOBILITY_ITEM_COUNT = 5
TOTAL_ITEM_COUNT = TIPI_ITEM_COUNT + MOBILITY_ITEM_COUNT


# ---------------------------------------------------------------------------
# TIPI-TR item definitions
# ---------------------------------------------------------------------------


class TIPIItem(NamedTuple):
    """A single TIPI-TR questionnaire item."""

    number: int  # 1-indexed item number
    text_tr: str  # Turkish text (Atak 2013)
    text_en: str  # English translation (Gosling et al. 2003)
    trait: str  # OCEAN trait this item measures
    reversed: bool  # Whether to reverse-score (R = 8 - raw)


TIPI_TR_ITEMS: tuple[TIPIItem, ...] = (
    TIPIItem(
        1,
        "Kendimi ... biri olarak görüyorum: Dışa dönük, coşkulu",
        "I see myself as: Extraverted, enthusiastic",
        "extraversion",
        False,
    ),
    TIPIItem(
        2,
        "Kendimi ... biri olarak görüyorum: Eleştirici, kavgacı",
        "I see myself as: Critical, quarrelsome",
        "agreeableness",
        True,
    ),
    TIPIItem(
        3,
        "Kendimi ... biri olarak görüyorum: Güvenilir, disiplinli",
        "I see myself as: Dependable, self-disciplined",
        "conscientiousness",
        False,
    ),
    TIPIItem(
        4,
        "Kendimi ... biri olarak görüyorum: Endişeli, kolayca sinirlenen",
        "I see myself as: Anxious, easily upset",
        "neuroticism",
        False,
    ),
    TIPIItem(
        5,
        "Kendimi ... biri olarak görüyorum: Yeni deneyimlere açık, karmaşık",
        "I see myself as: Open to new experiences, complex",
        "openness",
        False,
    ),
    TIPIItem(
        6,
        "Kendimi ... biri olarak görüyorum: Çekingen, sessiz",
        "I see myself as: Reserved, quiet",
        "extraversion",
        True,
    ),
    TIPIItem(
        7,
        "Kendimi ... biri olarak görüyorum: Sempatik, sıcakkanlı",
        "I see myself as: Sympathetic, warm",
        "agreeableness",
        False,
    ),
    TIPIItem(
        8,
        "Kendimi ... biri olarak görüyorum: Dağınık, dikkatsiz",
        "I see myself as: Disorganized, careless",
        "conscientiousness",
        True,
    ),
    TIPIItem(
        9,
        "Kendimi ... biri olarak görüyorum: Sakin, duygusal olarak dengeli",
        "I see myself as: Calm, emotionally stable",
        "neuroticism",
        True,
    ),
    TIPIItem(
        10,
        "Kendimi ... biri olarak görüyorum: Geleneksel, yaratıcı olmayan",
        "I see myself as: Conventional, uncreative",
        "openness",
        True,
    ),
)


# ---------------------------------------------------------------------------
# Mobility supplement item definitions
# ---------------------------------------------------------------------------


class MobilityItem(NamedTuple):
    """A mobility supplement questionnaire item."""

    number: int  # 1-indexed (11-15 in full survey)
    text_tr: str
    text_en: str
    attribute: str  # Which routing attribute this maps to
    reversed: bool


MOBILITY_ITEMS: tuple[MobilityItem, ...] = (
    MobilityItem(
        11,
        "Kampüste yeni yollar keşfetmekten hoşlanırım",
        "I enjoy discovering new paths and shortcuts on campus",
        "sensation_seeking",
        False,
    ),
    MobilityItem(
        12,
        "Her zaman en kısa yolu tercih ederim, manzara önemli değil",
        "I always prefer the fastest route, scenery doesn't matter",
        "time_priority",
        False,
    ),
    MobilityItem(
        13,
        "Mümkün olduğunca dik merdiven ve yokuşlardan kaçınırım",
        "I avoid steep stairs and hills whenever possible",
        "elevation_avoidance",
        False,
    ),
    MobilityItem(
        14,
        "Kalabalık yollardan yürümek beni rahatsız etmez",
        "Walking on crowded paths doesn't bother me",
        "crowd_tolerance",
        False,
    ),
    MobilityItem(
        15,
        "Macera dolu veya alışılmadık güzergahları denemeyi severim",
        "I like trying adventurous or unusual routes",
        "sensation_seeking",
        False,
    ),
)


# ---------------------------------------------------------------------------
# Survey response container
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class SurveyResponse:
    """Raw Likert responses for all 15 survey items.

    Items 1-10: TIPI-TR (7-point Likert, 1=strongly disagree to 7=strongly agree)
    Items 11-15: Mobility supplement (same scale)
    """

    responses: tuple[int, ...]

    def __post_init__(self) -> None:
        if len(self.responses) != TOTAL_ITEM_COUNT:
            msg = f"Expected {TOTAL_ITEM_COUNT} responses, got {len(self.responses)}"
            raise ValueError(msg)
        for i, val in enumerate(self.responses, start=1):
            if not LIKERT_MIN <= val <= LIKERT_MAX:
                msg = f"Item {i}: value {val} not in [{LIKERT_MIN}, {LIKERT_MAX}]"
                raise ValueError(msg)

    @property
    def tipi_responses(self) -> tuple[int, ...]:
        """TIPI-TR responses (items 1-10)."""
        return self.responses[:TIPI_ITEM_COUNT]

    @property
    def mobility_responses(self) -> tuple[int, ...]:
        """Mobility supplement responses (items 11-15)."""
        return self.responses[TIPI_ITEM_COUNT:]


# ---------------------------------------------------------------------------
# Scoring functions
# ---------------------------------------------------------------------------


def _reverse_score(raw: int) -> int:
    """Reverse-score a 7-point Likert item: R = 8 - raw."""
    return (LIKERT_MIN + LIKERT_MAX) - raw


def score_tipi_tr(responses: tuple[int, ...]) -> dict[str, float]:
    """Score TIPI-TR responses into OCEAN trait scores.

    Each trait is the average of its two items (one may be reverse-scored),
    normalized to [0, 1].

    Returns:
        Dict with keys: openness, conscientiousness, extraversion,
        agreeableness, neuroticism. Values in [0.0, 1.0].
    """
    if len(responses) != TIPI_ITEM_COUNT:
        msg = f"Expected {TIPI_ITEM_COUNT} responses, got {len(responses)}"
        raise ValueError(msg)

    # Build scored values per trait
    trait_scores: dict[str, list[int]] = {
        "openness": [],
        "conscientiousness": [],
        "extraversion": [],
        "agreeableness": [],
        "neuroticism": [],
    }

    for item in TIPI_TR_ITEMS:
        raw = responses[item.number - 1]
        scored = _reverse_score(raw) if item.reversed else raw
        trait_scores[item.trait].append(scored)

    # Average and normalize each trait to [0, 1]
    result: dict[str, float] = {}
    for trait, scores in trait_scores.items():
        raw_avg = sum(scores) / len(scores)
        result[trait] = (raw_avg - LIKERT_MIN) / LIKERT_RANGE

    return result


def score_mobility_items(responses: tuple[int, ...]) -> dict[str, float]:
    """Score mobility supplement items.

    Returns:
        Dict with keys: sensation_seeking (average of items 11, 15),
        time_priority (item 12), elevation_avoidance (item 13),
        crowd_tolerance (item 14). All normalized to [0.0, 1.0].
    """
    if len(responses) != MOBILITY_ITEM_COUNT:
        msg = f"Expected {MOBILITY_ITEM_COUNT} responses, got {len(responses)}"
        raise ValueError(msg)

    # Items 11 and 15 both measure sensation seeking
    ss_items = []
    singles: dict[str, float] = {}

    for item in MOBILITY_ITEMS:
        raw = responses[item.number - TIPI_ITEM_COUNT - 1]
        scored = _reverse_score(raw) if item.reversed else raw
        normalized = (scored - LIKERT_MIN) / LIKERT_RANGE

        if item.attribute == "sensation_seeking":
            ss_items.append(normalized)
        else:
            singles[item.attribute] = normalized

    return {
        "sensation_seeking": sum(ss_items) / len(ss_items),
        **singles,
    }


# ---------------------------------------------------------------------------
# Full pipeline
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class SurveyResult:
    """Complete scored result from the full survey."""

    ocean_scores: dict[str, float]
    mobility_scores: dict[str, float]
    persona: PersonaProfile
    weights: MobilityWeights


def survey_to_persona(
    survey: SurveyResponse,
    *,
    config: WeightConfig | None = None,
) -> SurveyResult:
    """Convert raw survey responses to persona profile and routing weights.

    Full pipeline: responses → OCEAN scores → mobility scores →
    PersonaProfile → MobilityWeights.

    Args:
        survey: Raw Likert responses (15 items).
        config: MNL weight config. Defaults to literature-based.
    """
    ocean = score_tipi_tr(survey.tipi_responses)
    mobility = score_mobility_items(survey.mobility_responses)

    persona = PersonaProfile(
        openness=ocean["openness"],
        conscientiousness=ocean["conscientiousness"],
        extraversion=ocean["extraversion"],
        agreeableness=ocean["agreeableness"],
        neuroticism=ocean["neuroticism"],
        sensation_seeking=mobility["sensation_seeking"],
    )

    weights = derive_weights(persona, config=config)

    return SurveyResult(
        ocean_scores=ocean,
        mobility_scores=mobility,
        persona=persona,
        weights=weights,
    )
