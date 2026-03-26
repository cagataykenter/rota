#!/usr/bin/env python3
"""Generate participant codes for the field study.

Creates N random 6-char alphanumeric codes with block-randomized
A/B group assignment and inserts them into Supabase.

Usage:
    python scripts/generate_participant_codes.py --n 120
    python scripts/generate_participant_codes.py --n 120 --dry-run
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import secrets
import sys
from pathlib import Path

# Unambiguous alphabet (no 0/O, 1/I/L)
ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"


def generate_code(length: int = 6) -> str:
    """Generate a random alphanumeric code."""
    return "".join(secrets.choice(ALPHABET) for _ in range(length))


def generate_pseudonym(code: str) -> str:
    """Generate KVKK-compliant pseudonym from code."""
    return hashlib.sha256(code.encode()).hexdigest()[:12]


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate participant codes")
    parser.add_argument("--n", type=int, default=120, help="Number of codes")
    parser.add_argument("--dry-run", action="store_true", help="Print only")
    parser.add_argument(
        "--output", type=str, default="data/field_study/participant_codes.csv",
    )
    args = parser.parse_args()

    # Generate unique codes with block randomization (blocks of 4)
    codes = set()
    while len(codes) < args.n:
        codes.add(generate_code())

    participants = []
    code_list = sorted(codes)
    for i, code in enumerate(code_list):
        # Block randomization: alternating blocks of 4
        block = i // 4
        position = i % 4
        ab_group = "persona" if position < 2 else "control"

        participants.append({
            "participant_code": code,
            "pseudonym_id": generate_pseudonym(code),
            "ab_group": ab_group,
        })

    # Summary
    persona_n = sum(1 for p in participants if p["ab_group"] == "persona")
    control_n = sum(1 for p in participants if p["ab_group"] == "control")
    print(f"Generated {len(participants)} codes: "
          f"{persona_n} persona, {control_n} control")

    # Write CSV
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(participants[0].keys()))
        writer.writeheader()
        writer.writerows(participants)
    print(f"Saved to {output_path}")

    if args.dry_run:
        print("\n--- DRY RUN (first 10) ---")
        for p in participants[:10]:
            print(f"  {p['participant_code']}  {p['ab_group']:8s}  {p['pseudonym_id']}")
        return

    # Insert into Supabase
    try:
        from src.api.supabase_client import get_client

        client = get_client()
        # Insert in batches of 50
        for i in range(0, len(participants), 50):
            batch = participants[i:i + 50]
            client.table("participants").insert(batch).execute()
        print(f"Inserted {len(participants)} participants into Supabase")
    except Exception as e:
        print(f"Supabase insert failed: {e}", file=sys.stderr)
        print("Codes saved to CSV — you can import manually.")


if __name__ == "__main__":
    main()
