#!/usr/bin/env python3
"""Analyze Phase 1 Google Forms survey responses.

Scores TIPI-TR, computes OCEAN + SS traits, classifies archetypes,
checks eligibility, and prints a summary report.

Usage:
    python scripts/analyze_phase1_responses.py
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.core.classifier import PersonaClassifier
from src.core.persona import PersonaProfile, derive_weights

# ---------------------------------------------------------------------------
# Column mapping for Phase 1 CSV (20 data columns after header)
# ---------------------------------------------------------------------------
COL_TIMESTAMP = 0
COL_CONSENT = 1
COL_AFFILIATION = 2
COL_WALKS = 3
COL_CAMPUS = 4
COL_CONTACT = 5
COL_TIPI_START = 6  # items 1-10 (cols 6-15)
COL_SS_START = 16  # 2 sensation seeking items (cols 16-17)
COL_MODE_START = 18  # 4 mode prefs: walk, shuttle, bike, scooter (cols 18-21)

WALKS_MAP = {
    "Hiç yürümüyorum / Never": 0,
    "Hic yurumuyorum / Never": 0,
    "1-2 kez / 1-2 times": 1,
    "3-4 kez / 3-4 times": 3,
    "5-7 kez / 5-7 times": 5,
    "7'den fazla / More than 7": 8,
}

ARCHETYPE_TR = {
    "Explorer": "Kaşif",
    "Efficient": "Verimli",
    "Social": "Sosyal",
    "Reserved": "Temkinli",
    "Balanced": "Dengeli",
}


def parse_walks(value: str) -> int:
    """Parse walks per week response."""
    value = value.strip()
    for key, val in WALKS_MAP.items():
        if key in value:
            return val
    try:
        return int(value)
    except ValueError:
        return 0


def score_tipi(items: list[int]) -> dict[str, float]:
    """Score TIPI-TR from 10 raw items (1-7 Likert).

    Scoring (Gosling et al. 2003, Atak 2013):
      E = avg(item1, 8-item6)
      A = avg(8-item2, item7)
      C = avg(item3, 8-item8)
      N = avg(item4, 8-item9)
      O = avg(item5, 8-item10)

    Returns traits normalized to [0, 1].
    """
    i = items  # shorthand, 0-indexed
    raw = {
        "extraversion": (i[0] + (8 - i[5])) / 2,
        "agreeableness": ((8 - i[1]) + i[6]) / 2,
        "conscientiousness": (i[2] + (8 - i[7])) / 2,
        "neuroticism": (i[3] + (8 - i[8])) / 2,
        "openness": (i[4] + (8 - i[9])) / 2,
    }
    # Normalize from 1-7 to 0-1
    return {k: (v - 1) / 6 for k, v in raw.items()}


def analyze(csv_path: Path) -> None:
    """Run full Phase 1 analysis."""
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = list(reader)

    n_total = len(rows)
    print(f"\n{'=' * 60}")
    print(f"PHASE 1 SURVEY ANALYSIS — {n_total} responses")
    print(f"{'=' * 60}\n")

    # --- Parse all responses ---
    participants = []
    for idx, row in enumerate(rows, 1):
        affiliation = row[COL_AFFILIATION].strip()
        walks = parse_walks(row[COL_WALKS])
        campus = row[COL_CAMPUS].strip()
        contact = row[COL_CONTACT].strip()

        # TIPI-TR items
        tipi_raw = [int(row[COL_TIPI_START + j]) for j in range(10)]
        ocean = score_tipi(tipi_raw)

        # Sensation seeking (2 items, 1-7 scale → 0-1)
        ss1 = int(row[COL_SS_START])
        ss2 = int(row[COL_SS_START + 1])
        ss = ((ss1 + ss2) / 2 - 1) / 6

        # Mode preferences (1-7)
        mode_walk = int(row[COL_MODE_START])
        mode_shuttle = int(row[COL_MODE_START + 1])
        mode_bike = int(row[COL_MODE_START + 2])
        mode_scooter = int(row[COL_MODE_START + 3])

        # Eligibility: affiliated + walks 3+/week
        eligible = walks >= 3

        participants.append(
            {
                "id": idx,
                "contact": contact,
                "campus": campus,
                "walks": walks,
                "eligible": eligible,
                "O": ocean["openness"],
                "C": ocean["conscientiousness"],
                "E": ocean["extraversion"],
                "A": ocean["agreeableness"],
                "N": ocean["neuroticism"],
                "SS": ss,
                "mode_walk": mode_walk,
                "mode_shuttle": mode_shuttle,
                "mode_bike": mode_bike,
                "mode_scooter": mode_scooter,
            }
        )

    # --- Eligibility ---
    eligible = [p for p in participants if p["eligible"]]
    ineligible = [p for p in participants if not p["eligible"]]

    print("ELIGIBILITY (walks >= 3/week)")
    print(f"  Eligible:   {len(eligible)}/{n_total}")
    print(f"  Ineligible: {len(ineligible)}/{n_total}")
    if ineligible:
        print("  Screened out (1-2 walks/week):")
        for p in ineligible:
            print(f"    #{p['id']} — {p['contact'][:30]}")
    print()

    # --- Campus distribution ---
    campuses: dict[str, int] = {}
    for p in participants:
        c = p["campus"]
        short = (
            "South"
            if "Güney" in c or "South" in c
            else "North"
            if "Kuzey" in c or "North" in c
            else "Multiple"
            if "Birden" in c or "Multiple" in c
            else c[:20]
        )
        campuses[short] = campuses.get(short, 0) + 1

    print("CAMPUS DISTRIBUTION")
    for campus, count in sorted(campuses.items(), key=lambda x: -x[1]):
        print(f"  {campus:12s}: {count:3d} ({count / n_total * 100:.0f}%)")
    print()

    # --- OCEAN + SS descriptive stats ---
    traits = ["O", "C", "E", "A", "N", "SS"]
    trait_names = {
        "O": "Openness",
        "C": "Conscientiousness",
        "E": "Extraversion",
        "A": "Agreeableness",
        "N": "Neuroticism",
        "SS": "Sensation Seeking",
    }

    print("TRAIT SCORES (0-1 scale, all respondents)")
    print(f"  {'Trait':<22s} {'Mean':>6s} {'SD':>6s} {'Min':>6s} {'Max':>6s}")
    print(f"  {'-' * 46}")

    trait_arrays = {}
    for t in traits:
        vals = np.array([p[t] for p in participants])
        trait_arrays[t] = vals
        print(
            f"  {trait_names[t]:<22s} "
            f"{vals.mean():6.3f} {vals.std():6.3f} "
            f"{vals.min():6.3f} {vals.max():6.3f}"
        )
    print()

    # --- Compare with Turkish norms (Atak 2013) ---
    turkish_norms = {
        "O": (0.62, 0.14),
        "C": (0.57, 0.13),
        "E": (0.48, 0.15),
        "A": (0.56, 0.12),
        "N": (0.43, 0.15),
        "SS": (0.48, 0.14),
    }

    print("COMPARISON WITH TURKISH NORMS (Atak 2013)")
    print(f"  {'Trait':<22s} {'Sample':>7s} {'Norm':>7s} {'Diff':>7s}")
    print(f"  {'-' * 46}")
    for t in traits:
        sample_mean = trait_arrays[t].mean()
        norm_mean, _ = turkish_norms[t]
        diff = sample_mean - norm_mean
        marker = " *" if abs(diff) > 0.08 else ""
        print(f"  {trait_names[t]:<22s} {sample_mean:7.3f} {norm_mean:7.3f} {diff:+7.3f}{marker}")
    print("  (* = >0.08 deviation from norm)\n")

    # --- Classify archetypes ---
    classifier = PersonaClassifier.default()
    archetype_counts: dict[str, int] = {}
    archetype_list = []

    for p in participants:
        persona = PersonaProfile(
            openness=p["O"],
            conscientiousness=p["C"],
            extraversion=p["E"],
            agreeableness=p["A"],
            neuroticism=p["N"],
            sensation_seeking=p["SS"],
        )
        result = classifier.classify(persona)
        arch = result.archetype.name
        archetype_list.append(arch)
        archetype_counts[arch] = archetype_counts.get(arch, 0) + 1

        # Derive routing weights
        weights = derive_weights(persona)
        p["archetype"] = arch
        p["weights"] = weights

    print("ARCHETYPE DISTRIBUTION")
    for arch, count in sorted(archetype_counts.items(), key=lambda x: -x[1]):
        tr_name = ARCHETYPE_TR.get(arch, arch)
        print(f"  {arch:12s} ({tr_name:10s}): {count:3d} ({count / n_total * 100:.0f}%)")
    print()

    # --- Mode preference summary ---
    print("MODE PREFERENCES (1-7 Likert, all respondents)")
    mode_labels = [
        ("mode_walk", "Walking"),
        ("mode_shuttle", "Shuttle"),
        ("mode_bike", "Bicycle"),
        ("mode_scooter", "E-Scooter"),
    ]
    print(f"  {'Mode':<12s} {'Mean':>6s} {'SD':>6s} {'Min':>4s} {'Max':>4s}")
    print(f"  {'-' * 36}")
    for key, label in mode_labels:
        vals = np.array([p[key] for p in participants])
        print(
            f"  {label:<12s} {vals.mean():6.2f} {vals.std():6.2f} "
            f"{vals.min():4.0f} {vals.max():4.0f}"
        )
    print()

    # --- Eligible participant detail table ---
    print("ELIGIBLE PARTICIPANTS FOR PHASE 2")
    print(
        f"  {'#':>3s} {'Arch':>10s} {'O':>5s} {'C':>5s} {'E':>5s} "
        f"{'A':>5s} {'N':>5s} {'SS':>5s} {'Campus':>8s} {'Walks':>5s}"
    )
    print(f"  {'-' * 70}")
    for p in eligible:
        campus_short = (
            "South"
            if "Güney" in p["campus"] or "South" in p["campus"]
            else "North"
            if "Kuzey" in p["campus"] or "North" in p["campus"]
            else "Multi"
        )
        print(
            f"  {p['id']:3d} {p['archetype']:>10s} "
            f"{p['O']:5.2f} {p['C']:5.2f} {p['E']:5.2f} "
            f"{p['A']:5.2f} {p['N']:5.2f} {p['SS']:5.2f} "
            f"{campus_short:>8s} {p['walks']:5d}"
        )
    print()

    # --- Phase 2 selection recommendation ---
    n_eligible = len(eligible)
    print("PHASE 2 SELECTION RECOMMENDATION")
    print(f"  Eligible pool: {n_eligible} participants")
    print(f"  Archetype coverage: {len(archetype_counts)} types represented")

    # Check if we have enough per archetype for balanced A/B
    min_per_arch = min(archetype_counts.values()) if archetype_counts else 0
    print(f"  Smallest archetype: {min_per_arch} participants")
    if n_eligible >= 20:
        print("  Status: READY for Phase 2 pilot (>= 20 eligible)")
    else:
        print(f"  Status: NEED MORE RESPONSES ({n_eligible}/20 minimum)")
    print()

    # --- Summary ---
    print(f"{'=' * 60}")
    print("SUMMARY")
    print(f"  Total responses:    {n_total}")
    print(f"  Eligible (3+ walks): {n_eligible}")
    print(f"  Archetypes found:   {len(archetype_counts)}")
    print(f"  Campuses covered:   {len(campuses)}")
    print(
        f"  All undergraduates: {'Yes' if all('Lisans' in r[COL_AFFILIATION] for r in rows) else 'No'}"
    )
    print(f"{'=' * 60}\n")


if __name__ == "__main__":
    csv_file = PROJECT_ROOT / (
        "Kampüs Yürüyüş Tercihleri Araştırması _ Campus Walking Preferences "
        "Study  (Yanıtlar) - Form Yanıtları 1.csv"
    )
    if not csv_file.exists():
        print(f"CSV not found: {csv_file}")
        sys.exit(1)
    analyze(csv_file)
