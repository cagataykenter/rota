#!/usr/bin/env python3
"""Process Google Forms survey responses into a classified participant pool.

Reads the CSV export from Google Forms, scores TIPI-TR and BFI-2-XS,
classifies participants into archetypes, computes convergent validity,
and outputs a participant pool ready for Phase 2 selection.

Usage:
    python scripts/process_survey_pool.py --input survey_responses.csv
    python scripts/process_survey_pool.py --input survey_responses.csv --output pool.csv
"""

from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from scipy import stats

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.core.classifier import PersonaClassifier
from src.core.persona import PersonaProfile, derive_weights
from src.core.survey import score_mobility_items, score_tipi_tr
from src.core.bfi2xs import score_bfi2xs

# ---------------------------------------------------------------------------
# Google Forms column mapping
# ---------------------------------------------------------------------------

# These column indices assume the Google Forms CSV export format.
# Adjust if your form has different ordering.
# Column 0 = Timestamp, Column 1 = Email (if collected by Google)

COLS = {
    "timestamp": 0,
    "email_google": 1,
    # Section 1: Eligibility
    "consent": 2,
    "affiliation": 3,
    "walks_per_week": 4,
    "primary_campus": 5,
    "contact_info": 6,
    # Section 2: TIPI-TR (items 1-10)
    "tipi_start": 7,
    "tipi_end": 17,  # exclusive
    # Section 3: Mobility (items 11-15)
    "mobility_start": 17,
    "mobility_end": 22,  # exclusive
    # Section 4: BFI-2-XS (items 1-15)
    "bfi_start": 22,
    "bfi_end": 37,  # exclusive
    # Section 5: Transport modes (items 16-20)
    "transport_start": 37,
    "transport_end": 42,  # exclusive
}


# ---------------------------------------------------------------------------
# Likert text → number mapping
# ---------------------------------------------------------------------------

LIKERT_7PT = {
    "Kesinlikle katilmiyorum": 1,
    "Katilmiyorum": 2,
    "Biraz katilmiyorum": 3,
    "Ne katiliyorum ne katilmiyorum": 4,
    "Biraz katiliyorum": 5,
    "Katiliyorum": 6,
    "Kesinlikle katiliyorum": 7,
}

LIKERT_5PT = {
    "Kesinlikle katilmiyorum": 1,
    "Katilmiyorum": 2,
    "Ne katiliyorum ne katilmiyorum": 3,
    "Katiliyorum": 4,
    "Kesinlikle katiliyorum": 5,
}

# Also handle numeric strings directly
def parse_likert(value: str, scale: int = 7) -> int:
    """Parse a Likert response from Google Forms CSV."""
    value = value.strip()
    # Try numeric first
    try:
        num = int(value)
        if 1 <= num <= scale:
            return num
    except ValueError:
        pass
    # Try text mapping
    mapping = LIKERT_7PT if scale == 7 else LIKERT_5PT
    if value in mapping:
        return mapping[value]
    msg = f"Cannot parse Likert response: '{value}' (scale={scale})"
    raise ValueError(msg)


# ---------------------------------------------------------------------------
# Eligibility filtering
# ---------------------------------------------------------------------------

EXCLUDED_AFFILIATIONS = {"Bogazici Universitesi ile baglantim yok"}
MIN_WALKS_PER_WEEK = 3

WALKS_MAP = {
    "Hic yurumuyorum": 0,
    "1-2 kez": 1,
    "3-4 kez": 3,
    "5-7 kez": 5,
    "7'den fazla": 8,
}


def parse_walks(value: str) -> int:
    """Parse walks per week response."""
    value = value.strip()
    if value in WALKS_MAP:
        return WALKS_MAP[value]
    try:
        return int(value)
    except ValueError:
        return 0


# ---------------------------------------------------------------------------
# Main processing
# ---------------------------------------------------------------------------

@dataclass
class ParticipantRecord:
    """A single processed participant."""

    respondent_id: int
    timestamp: str
    contact: str
    affiliation: str
    campus: str
    walks_per_week: int
    # TIPI-TR scores
    O_tipi: float
    C_tipi: float
    E_tipi: float
    A_tipi: float
    N_tipi: float
    SS: float
    # BFI-2-XS scores
    O_bfi: float
    C_bfi: float
    E_bfi: float
    A_bfi: float
    N_bfi: float
    # Classification
    archetype: str
    archetype_tr: str
    confidence: float
    distance: float
    # Transport mode preferences
    shuttle_pref: float
    scooter_affinity: float
    bicycle_affinity: float
    car_dependence: float
    transfer_tolerance: float
    # Routing weights
    w_time: float
    w_scenic: float
    w_elevation: float
    w_reliability: float
    w_carbon: float
    w_crowding: float
    w_weather: float
    w_lighting: float
    # Eligibility
    eligible: bool


def process_row(
    row: list[str],
    idx: int,
    classifier: PersonaClassifier,
) -> ParticipantRecord | None:
    """Process a single CSV row into a ParticipantRecord."""
    try:
        # Parse eligibility
        affiliation = row[COLS["affiliation"]].strip()
        walks = parse_walks(row[COLS["walks_per_week"]])
        campus = row[COLS["primary_campus"]].strip()
        contact = row[COLS["contact_info"]].strip()
        timestamp = row[COLS["timestamp"]].strip()

        eligible = (
            affiliation not in EXCLUDED_AFFILIATIONS
            and walks >= MIN_WALKS_PER_WEEK
        )

        # Parse TIPI-TR (7-point)
        tipi_raw = tuple(
            parse_likert(row[i], scale=7)
            for i in range(COLS["tipi_start"], COLS["tipi_end"])
        )
        ocean_tipi = score_tipi_tr(tipi_raw)

        # Parse mobility supplement (7-point)
        mobility_raw = tuple(
            parse_likert(row[i], scale=7)
            for i in range(COLS["mobility_start"], COLS["mobility_end"])
        )
        mobility = score_mobility_items(mobility_raw)

        # Parse BFI-2-XS (5-point)
        bfi_raw = tuple(
            parse_likert(row[i], scale=5)
            for i in range(COLS["bfi_start"], COLS["bfi_end"])
        )
        ocean_bfi = score_bfi2xs(bfi_raw)

        # Parse transport mode preferences (7-point)
        transport_raw = [
            parse_likert(row[i], scale=7)
            for i in range(COLS["transport_start"], COLS["transport_end"])
        ]
        # Normalize to [0, 1]
        transport_norm = [(v - 1) / 6 for v in transport_raw]

        # Build persona profile
        persona = PersonaProfile(
            openness=ocean_tipi["openness"],
            conscientiousness=ocean_tipi["conscientiousness"],
            extraversion=ocean_tipi["extraversion"],
            agreeableness=ocean_tipi["agreeableness"],
            neuroticism=ocean_tipi["neuroticism"],
            sensation_seeking=mobility["sensation_seeking"],
        )

        # Classify
        result = classifier.classify(persona)

        # Derive routing weights
        weights = derive_weights(persona)

        return ParticipantRecord(
            respondent_id=idx,
            timestamp=timestamp,
            contact=contact,
            affiliation=affiliation,
            campus=campus,
            walks_per_week=walks,
            O_tipi=round(ocean_tipi["openness"], 4),
            C_tipi=round(ocean_tipi["conscientiousness"], 4),
            E_tipi=round(ocean_tipi["extraversion"], 4),
            A_tipi=round(ocean_tipi["agreeableness"], 4),
            N_tipi=round(ocean_tipi["neuroticism"], 4),
            SS=round(mobility["sensation_seeking"], 4),
            O_bfi=round(ocean_bfi["openness"], 4),
            C_bfi=round(ocean_bfi["conscientiousness"], 4),
            E_bfi=round(ocean_bfi["extraversion"], 4),
            A_bfi=round(ocean_bfi["agreeableness"], 4),
            N_bfi=round(ocean_bfi["neuroticism"], 4),
            archetype=result.archetype.name,
            archetype_tr=result.archetype.name_tr,
            confidence=round(result.confidence, 4),
            distance=round(result.distance, 4),
            shuttle_pref=round(transport_norm[0], 4),
            scooter_affinity=round(transport_norm[1], 4),
            bicycle_affinity=round(transport_norm[2], 4),
            car_dependence=round(transport_norm[3], 4),
            transfer_tolerance=round(transport_norm[4], 4),
            w_time=round(weights.time, 4),
            w_scenic=round(weights.scenic, 4),
            w_elevation=round(weights.elevation, 4),
            w_reliability=round(weights.reliability, 4),
            w_carbon=round(weights.carbon, 4),
            w_crowding=round(weights.crowding, 4),
            w_weather=round(weights.weather, 4),
            w_lighting=round(weights.lighting, 4),
            eligible=eligible,
        )
    except (ValueError, IndexError) as e:
        print(f"  WARNING: Row {idx} skipped: {e}")
        return None


def compute_convergent_validity(
    records: list[ParticipantRecord],
) -> dict[str, dict[str, float]]:
    """Compute TIPI-TR vs BFI-2-XS convergent validity."""
    traits = ["O", "C", "E", "A", "N"]
    results = {}

    for trait in traits:
        tipi_vals = [getattr(r, f"{trait}_tipi") for r in records]
        bfi_vals = [getattr(r, f"{trait}_bfi") for r in records]

        tipi_arr = np.array(tipi_vals)
        bfi_arr = np.array(bfi_vals)

        # Pearson correlation
        r_val, p_val = stats.pearsonr(tipi_arr, bfi_arr)

        # Cohen's d
        pooled_sd = np.sqrt(
            (np.std(tipi_arr, ddof=1) ** 2 + np.std(bfi_arr, ddof=1) ** 2) / 2
        )
        d = (np.mean(tipi_arr) - np.mean(bfi_arr)) / pooled_sd if pooled_sd > 0 else 0

        results[trait] = {
            "pearson_r": round(float(r_val), 4),
            "p_value": round(float(p_val), 4),
            "cohens_d": round(float(d), 4),
            "tipi_mean": round(float(np.mean(tipi_arr)), 4),
            "bfi_mean": round(float(np.mean(bfi_arr)), 4),
            "convergent": r_val > 0.50 and abs(d) < 0.50,
        }

    return results


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Process Google Forms survey into participant pool"
    )
    parser.add_argument(
        "--input", required=True, help="Path to Google Forms CSV export"
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output CSV path (default: participant_pool.csv in same dir)",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"ERROR: Input file not found: {input_path}")
        sys.exit(1)

    output_path = Path(args.output) if args.output else input_path.with_name(
        "participant_pool.csv"
    )

    # Initialize classifier
    classifier = PersonaClassifier()

    # Read and process
    print(f"Reading: {input_path}")
    with open(input_path) as f:
        reader = csv.reader(f)
        header = next(reader)  # skip header row
        rows = list(reader)

    print(f"Total responses: {len(rows)}")

    records: list[ParticipantRecord] = []
    for idx, row in enumerate(rows, start=1):
        record = process_row(row, idx, classifier)
        if record is not None:
            records.append(record)

    print(f"Successfully processed: {len(records)}")

    # Filter eligible
    eligible = [r for r in records if r.eligible]
    ineligible = len(records) - len(eligible)
    print(f"Eligible participants: {len(eligible)} (excluded: {ineligible})")

    # Archetype distribution
    print("\n--- Archetype Distribution (Eligible) ---")
    archetype_counts: dict[str, int] = {}
    for r in eligible:
        archetype_counts[r.archetype] = archetype_counts.get(r.archetype, 0) + 1
    for arch, count in sorted(archetype_counts.items()):
        pct = 100 * count / len(eligible) if eligible else 0
        print(f"  {arch:25s} {count:4d} ({pct:5.1f}%)")

    # Confidence stats
    confidences = [r.confidence for r in eligible]
    if confidences:
        print(f"\n--- Confidence Stats ---")
        print(f"  Mean:   {np.mean(confidences):.3f}")
        print(f"  Median: {np.median(confidences):.3f}")
        print(f"  Min:    {np.min(confidences):.3f}")
        print(f"  Max:    {np.max(confidences):.3f}")
        print(f"  >0.30:  {sum(1 for c in confidences if c > 0.30)}/{len(confidences)}")

    # Convergent validity
    if len(eligible) >= 10:
        print(f"\n--- Convergent Validity: TIPI-TR vs BFI-2-XS ---")
        validity = compute_convergent_validity(eligible)
        print(f"  {'Trait':>5s}  {'r':>7s}  {'p':>7s}  {'d':>7s}  {'TIPI M':>7s}  {'BFI M':>7s}  {'OK?':>4s}")
        for trait, v in validity.items():
            ok = "YES" if v["convergent"] else "NO"
            print(
                f"  {trait:>5s}  {v['pearson_r']:7.3f}  {v['p_value']:7.4f}  "
                f"{v['cohens_d']:7.3f}  {v['tipi_mean']:7.3f}  {v['bfi_mean']:7.3f}  {ok:>4s}"
            )

    # Transport mode preferences
    if eligible:
        print(f"\n--- Transport Mode Preferences (Mean, Eligible) ---")
        print(f"  Shuttle preference:  {np.mean([r.shuttle_pref for r in eligible]):.3f}")
        print(f"  Scooter affinity:    {np.mean([r.scooter_affinity for r in eligible]):.3f}")
        print(f"  Bicycle affinity:    {np.mean([r.bicycle_affinity for r in eligible]):.3f}")
        print(f"  Car dependence:      {np.mean([r.car_dependence for r in eligible]):.3f}")
        print(f"  Transfer tolerance:  {np.mean([r.transfer_tolerance for r in eligible]):.3f}")

    # Write output
    if records:
        fieldnames = list(ParticipantRecord.__dataclass_fields__.keys())
        with open(output_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in records:
                writer.writerow(asdict(r))
        print(f"\nOutput written: {output_path}")
        print(f"  Total rows: {len(records)}")
        print(f"  Eligible rows: {len(eligible)}")

    # Selection recommendation
    if eligible:
        print(f"\n--- Phase 2 Selection Recommendation ---")
        target_per_archetype = 20  # 16 needed + buffer
        for arch in sorted(archetype_counts.keys()):
            count = archetype_counts[arch]
            status = "OK" if count >= target_per_archetype else f"NEED {target_per_archetype - count} MORE"
            print(f"  {arch:25s} {count:4d} / {target_per_archetype}  {status}")


if __name__ == "__main__":
    main()
