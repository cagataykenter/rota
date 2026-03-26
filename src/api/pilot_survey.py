"""Anket sayfaları — kişilik anketi ve çalışma sonu değerlendirmesi.

Thin router that re-exports page functions and shared constants
from sub-modules:
  - pilot_survey_tipi: TIPI-TR anketi + persona sonucu
  - pilot_survey_post: SUS + memnuniyet + NPS + teşekkür
"""

from __future__ import annotations

from src.api.pilot_survey_post import (
    CUSTOM_ITEMS,
    SUS_ITEMS,
    page_post_survey,
    page_thank_you,
)
from src.api.pilot_survey_tipi import (
    LIKERT_LABELS,
    MOBILITY_ITEMS_DATA,
    TIPI_TR_ITEMS_DATA,
    page_persona_result,
    page_survey,
)

__all__ = [
    "CUSTOM_ITEMS",
    "LIKERT_LABELS",
    "MOBILITY_ITEMS_DATA",
    "SUS_ITEMS",
    "TIPI_TR_ITEMS_DATA",
    "page_persona_result",
    "page_post_survey",
    "page_survey",
    "page_thank_you",
]
