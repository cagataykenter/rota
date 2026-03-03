"""BFI-2-XS survey instrument and scoring logic.

Implements the Big Five Inventory-2 Extra-Short form (Soto & John, 2017;
Turkish: Cemalcilar et al., 2021). 15 items, 3 per trait, 5-point Likert.

Provides convergent validity with TIPI-TR and better cluster separation
due to 3 items per trait (vs TIPI's 2).

References:
    - Soto, C.J. & John, O.P. (2017). BFI-2: Original 60-item inventory.
    - Cemalcilar, Z. et al. (2021). Turkish BFI-2-XS validation.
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

BFI2XS_LIKERT_MIN = 1
BFI2XS_LIKERT_MAX = 5
BFI2XS_LIKERT_RANGE = BFI2XS_LIKERT_MAX - BFI2XS_LIKERT_MIN  # 4

BFI2XS_ITEM_COUNT = 15
BFI2XS_ITEMS_PER_TRAIT = 3

# Mobility supplement is shared with TIPI-TR (same 5 items, but on 5-pt scale)
BFI2XS_MOBILITY_ITEM_COUNT = 5
BFI2XS_TOTAL_ITEM_COUNT = BFI2XS_ITEM_COUNT + BFI2XS_MOBILITY_ITEM_COUNT


# ---------------------------------------------------------------------------
# BFI-2-XS item definitions
# ---------------------------------------------------------------------------

class BFI2XSItem(NamedTuple):
    """A single BFI-2-XS questionnaire item."""

    number: int       # 1-indexed item number
    text_en: str      # English text (Soto & John, 2017)
    text_tr: str      # Turkish text (Cemalcilar et al., 2021)
    trait: str        # Big Five trait
    reversed: bool    # Whether to reverse-score (R = 6 - raw)


BFI2XS_ITEMS: tuple[BFI2XSItem, ...] = (
    # --- Extraversion ---
    BFI2XSItem(
        1,
        "Tends to be quiet",
        "Sessiz biri olma egilimindedir",
        "extraversion", True,
    ),
    BFI2XSItem(
        6,
        "Is dominant, acts as a leader",
        "Baskin biridir, lider gibi davranir",
        "extraversion", False,
    ),
    BFI2XSItem(
        11,
        "Is full of energy",
        "Enerji doludur",
        "extraversion", False,
    ),
    # --- Agreeableness ---
    BFI2XSItem(
        2,
        "Is compassionate, has a soft heart",
        "Merhametlidir, yumusak kalplidir",
        "agreeableness", False,
    ),
    BFI2XSItem(
        7,
        "Is sometimes rude to others",
        "Bazen baskalarina kaba davranir",
        "agreeableness", True,
    ),
    BFI2XSItem(
        12,
        "Assumes the best about people",
        "Insanlar hakkinda en iyisini varsayar",
        "agreeableness", False,
    ),
    # --- Conscientiousness ---
    BFI2XSItem(
        3,
        "Tends to be disorganized",
        "Dagnik olma egilimindedir",
        "conscientiousness", True,
    ),
    BFI2XSItem(
        8,
        "Has difficulty getting started on tasks",
        "Islere baslamakta zorluk ceker",
        "conscientiousness", True,
    ),
    BFI2XSItem(
        13,
        "Is reliable, can always be counted on",
        "Guvenilirdir, her zaman guvenebilirsiniz",
        "conscientiousness", False,
    ),
    # --- Neuroticism (Negative Emotionality) ---
    BFI2XSItem(
        4,
        "Worries a lot",
        "Cok endise eder",
        "neuroticism", False,
    ),
    BFI2XSItem(
        9,
        "Tends to feel depressed, blue",
        "Kendini depresif, kederli hissetme egilimindedir",
        "neuroticism", False,
    ),
    BFI2XSItem(
        14,
        "Is emotionally stable, not easily upset",
        "Duygusal olarak dengelidir, kolayca uzulmez",
        "neuroticism", True,
    ),
    # --- Openness (Open-Mindedness) ---
    BFI2XSItem(
        5,
        "Is fascinated by art, music, or literature",
        "Sanat, muzik veya edebiyata merak duyar",
        "openness", False,
    ),
    BFI2XSItem(
        10,
        "Has little interest in abstract ideas",
        "Soyut fikirlere cok az ilgi duyar",
        "openness", True,
    ),
    BFI2XSItem(
        15,
        "Is original, comes up with new ideas",
        "Orijinaldir, yeni fikirler uretir",
        "openness", False,
    ),
)

# Item lookup by number for efficient access
_ITEMS_BY_NUMBER: dict[int, BFI2XSItem] = {
    item.number: item for item in BFI2XS_ITEMS
}


# ---------------------------------------------------------------------------
# Mobility supplement (shared, 5-point Likert variant)
# ---------------------------------------------------------------------------

class BFI2XSMobilityItem(NamedTuple):
    """Mobility supplement item adapted for BFI-2-XS 5-point scale."""

    number: int       # 16-20 in full survey
    text_tr: str
    text_en: str
    attribute: str
    reversed: bool


BFI2XS_MOBILITY_ITEMS: tuple[BFI2XSMobilityItem, ...] = (
    BFI2XSMobilityItem(
        16,
        "Kampuste yeni yollar kesfetmekten hoslanirim",
        "I enjoy discovering new paths and shortcuts on campus",
        "sensation_seeking", False,
    ),
    BFI2XSMobilityItem(
        17,
        "Her zaman en kisa yolu tercih ederim, manzara onemli degil",
        "I always prefer the fastest route, scenery doesn't matter",
        "time_priority", False,
    ),
    BFI2XSMobilityItem(
        18,
        "Mumkun oldugunca dik merdiven ve yokuslardan kacinirim",
        "I avoid steep stairs and hills whenever possible",
        "elevation_avoidance", False,
    ),
    BFI2XSMobilityItem(
        19,
        "Kalabalik yollardan yurumek beni rahatsiz etmez",
        "Walking on crowded paths doesn't bother me",
        "crowd_tolerance", False,
    ),
    BFI2XSMobilityItem(
        20,
        "Macera dolu veya alisilmadik guzergahlari denemeyi severim",
        "I like trying adventurous or unusual routes",
        "sensation_seeking", False,
    ),
)


# ---------------------------------------------------------------------------
# Survey response container
# ---------------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class BFI2XSResponse:
    """Raw Likert responses for all 20 BFI-2-XS survey items.

    Items 1-15: BFI-2-XS (5-point Likert, 1=disagree strongly to 5=agree strongly)
    Items 16-20: Mobility supplement (same 5-point scale)
    """

    responses: tuple[int, ...]

    def __post_init__(self) -> None:
        if len(self.responses) != BFI2XS_TOTAL_ITEM_COUNT:
            msg = (
                f"Expected {BFI2XS_TOTAL_ITEM_COUNT} responses, "
                f"got {len(self.responses)}"
            )
            raise ValueError(msg)
        for i, val in enumerate(self.responses, start=1):
            if not BFI2XS_LIKERT_MIN <= val <= BFI2XS_LIKERT_MAX:
                msg = (
                    f"Item {i}: value {val} not in "
                    f"[{BFI2XS_LIKERT_MIN}, {BFI2XS_LIKERT_MAX}]"
                )
                raise ValueError(msg)

    @property
    def bfi2xs_responses(self) -> tuple[int, ...]:
        """BFI-2-XS personality responses (items 1-15)."""
        return self.responses[:BFI2XS_ITEM_COUNT]

    @property
    def mobility_responses(self) -> tuple[int, ...]:
        """Mobility supplement responses (items 16-20)."""
        return self.responses[BFI2XS_ITEM_COUNT:]


# ---------------------------------------------------------------------------
# Scoring functions
# ---------------------------------------------------------------------------

def _reverse_score_5pt(raw: int) -> int:
    """Reverse-score a 5-point Likert item: R = 6 - raw."""
    return (BFI2XS_LIKERT_MIN + BFI2XS_LIKERT_MAX) - raw


def score_bfi2xs(responses: tuple[int, ...]) -> dict[str, float]:
    """Score BFI-2-XS responses into OCEAN trait scores.

    Each trait is the average of its 3 items (some reverse-scored),
    normalized to [0, 1].

    Returns:
        Dict with keys: openness, conscientiousness, extraversion,
        agreeableness, neuroticism. Values in [0.0, 1.0].
    """
    if len(responses) != BFI2XS_ITEM_COUNT:
        msg = f"Expected {BFI2XS_ITEM_COUNT} responses, got {len(responses)}"
        raise ValueError(msg)

    trait_scores: dict[str, list[int]] = {
        "openness": [],
        "conscientiousness": [],
        "extraversion": [],
        "agreeableness": [],
        "neuroticism": [],
    }

    # Items are not stored in order 1-15; sort by number for index mapping
    sorted_items = sorted(BFI2XS_ITEMS, key=lambda x: x.number)
    for item in sorted_items:
        raw = responses[item.number - 1]
        scored = _reverse_score_5pt(raw) if item.reversed else raw
        trait_scores[item.trait].append(scored)

    result: dict[str, float] = {}
    for trait, scores in trait_scores.items():
        raw_avg = sum(scores) / len(scores)
        result[trait] = (raw_avg - BFI2XS_LIKERT_MIN) / BFI2XS_LIKERT_RANGE

    return result


def score_bfi2xs_mobility(responses: tuple[int, ...]) -> dict[str, float]:
    """Score BFI-2-XS mobility supplement items (5-point scale).

    Returns:
        Dict with keys: sensation_seeking, time_priority,
        elevation_avoidance, crowd_tolerance. All in [0.0, 1.0].
    """
    if len(responses) != BFI2XS_MOBILITY_ITEM_COUNT:
        msg = (
            f"Expected {BFI2XS_MOBILITY_ITEM_COUNT} responses, "
            f"got {len(responses)}"
        )
        raise ValueError(msg)

    ss_items: list[float] = []
    singles: dict[str, float] = {}

    for item in BFI2XS_MOBILITY_ITEMS:
        raw = responses[item.number - BFI2XS_ITEM_COUNT - 1]
        scored = _reverse_score_5pt(raw) if item.reversed else raw
        normalized = (scored - BFI2XS_LIKERT_MIN) / BFI2XS_LIKERT_RANGE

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
class BFI2XSResult:
    """Complete scored result from the BFI-2-XS survey."""

    ocean_scores: dict[str, float]
    mobility_scores: dict[str, float]
    persona: PersonaProfile
    weights: MobilityWeights


def bfi2xs_to_persona(
    survey: BFI2XSResponse,
    *,
    config: WeightConfig | None = None,
) -> BFI2XSResult:
    """Convert BFI-2-XS responses to persona profile and routing weights.

    Full pipeline: responses -> OCEAN scores -> mobility scores ->
    PersonaProfile -> MobilityWeights.

    Args:
        survey: Raw Likert responses (20 items).
        config: MNL weight config. Defaults to literature-based.
    """
    ocean = score_bfi2xs(survey.bfi2xs_responses)
    mobility = score_bfi2xs_mobility(survey.mobility_responses)

    persona = PersonaProfile(
        openness=ocean["openness"],
        conscientiousness=ocean["conscientiousness"],
        extraversion=ocean["extraversion"],
        agreeableness=ocean["agreeableness"],
        neuroticism=ocean["neuroticism"],
        sensation_seeking=mobility["sensation_seeking"],
    )

    weights = derive_weights(persona, config=config)

    return BFI2XSResult(
        ocean_scores=ocean,
        mobility_scores=mobility,
        persona=persona,
        weights=weights,
    )
