"""Constants and archetype profiles for synthetic field study generation."""

from __future__ import annotations

from pathlib import Path

SEED = 2026
N_PARTICIPANTS = 80
POST_SURVEY_COUNT = 70  # 87.5% response rate
STUDY_DURATION_DAYS = 14
OUTPUT_DIR = Path("data/field_study")

# Bogazici University campus waypoints (lat, lon)
CAMPUS_WAYPOINTS: list[tuple[float, float]] = [
    (41.0835, 29.0487),  # South Campus — main gate
    (41.0842, 29.0452),  # South Campus — library
    (41.0855, 29.0470),  # South Campus — Kennedy Lodge
    (41.0862, 29.0435),  # South Campus — cafeteria
    (41.0870, 29.0500),  # South Campus — Albert Long Hall
    (41.0880, 29.0480),  # Hisar Campus — engineering
    (41.0895, 29.0460),  # Hisar Campus — dorms
    (41.0910, 29.0430),  # North Campus — ETA building
    (41.0905, 29.0410),  # North Campus — science center
    (41.0890, 29.0445),  # North Campus — sports field
]

DESTINATIONS = [
    "Library", "Cafeteria", "Engineering", "Science Center",
    "Dorms", "Sports Field", "Albert Long Hall",
]

ROUTE_NAMES = ["Main Road", "Scenic Path", "Shortcut via Steps"]

ARCHETYPE_NAMES = [
    "Efficient Commuter", "Explorer", "Anxious Walker",
    "Social Navigator", "Eco-Conscious",
]

# TIPI-TR archetype response profiles (10 items, 1-7 Likert)
# Items: 1=E+, 2=A+, 3=C+, 4=N+, 5=O+, 6=E-, 7=A-, 8=C-, 9=N-, 10=O-
ARCHETYPE_TIPI_MEANS: dict[str, list[float]] = {
    "Efficient Commuter": [4.0, 5.0, 6.5, 2.5, 3.5, 3.5, 2.5, 1.5, 5.5, 4.5],
    "Explorer":           [6.0, 5.0, 4.5, 3.0, 6.5, 2.0, 2.5, 3.5, 5.0, 1.5],
    "Anxious Walker":     [3.0, 5.5, 5.0, 6.0, 4.0, 5.0, 2.0, 3.0, 2.0, 4.0],
    "Social Navigator":   [6.5, 6.0, 4.0, 3.5, 5.5, 1.5, 1.5, 4.0, 4.5, 2.5],
    "Eco-Conscious":      [4.5, 6.5, 5.5, 3.0, 5.5, 3.5, 1.5, 2.5, 5.0, 2.5],
}

# Mobility items archetype means (5 items, 1-7)
ARCHETYPE_MOBILITY_MEANS: dict[str, list[float]] = {
    "Efficient Commuter": [6.5, 2.0, 2.0, 5.5, 3.0],
    "Explorer":           [3.0, 6.5, 5.5, 3.0, 4.0],
    "Anxious Walker":     [5.0, 2.5, 2.0, 6.5, 5.5],
    "Social Navigator":   [4.0, 5.0, 4.5, 4.0, 4.5],
    "Eco-Conscious":      [4.5, 4.0, 3.5, 4.0, 6.5],
}

# Open text responses (Turkish campus complaints/feedback)
OPEN_TEXT_POOL = [
    "Merdivenlerde aydinlatma yetersiz, aksam yurumeleri zor.",
    "Yagmurda yurumek cok zor, ust gecit ya da sundurma olsa iyi olur.",
    "Kuzey kampuse cikis cok yorucu, alternatif yol onerileri faydali.",
    "Uygulama guzel ama GPS sinyal kaybi oluyor binalarin icinde.",
    "Kampuste bisiklet yolu olsa harika olur.",
    "Kafeterya yolu hep kalabalik, tenha rota onerileri ise yariyor.",
    "Harita uzerinde merdiven gosterilmesi cok iyi bir ozellik.",
    "Daha fazla yesillik iceren rotalar tercih ederim.",
    "Kis aylari buz tutan merdivenler tehlikeli, uyari sistemi olsa.",
    "Engelli erisimi icin uygun rota secenekleri eksik.",
    "Genel olarak memnunum, arayuzu basit ve anlasilir.",
    "Rota onerileri genellikle dogru ama bazen gereksiz uzun.",
]

TYPICAL_HOURS = [8, 9, 10, 12, 13, 14, 16, 17]
