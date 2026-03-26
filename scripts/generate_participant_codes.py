#!/usr/bin/env python3
"""Generate participant codes for the field study.

Creates N random 6-char hex codes with balanced A/B group assignment.
Outputs a CSV and Supabase INSERT SQL.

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

# Archetypes cycle for persona group targeting
ARCHETYPES = ["Explorer", "Efficient", "Cautious", "Social", "Reserved"]


def generate_code() -> str:
    """Generate a cryptographically random 6-char hex code."""
    return secrets.token_hex(3).upper()


def generate_pseudonym(code: str) -> str:
    """Generate KVKK-compliant pseudonym from code."""
    return hashlib.sha256(code.encode()).hexdigest()[:12]


def build_insert_sql(participants: list[dict]) -> str:
    """Build Supabase INSERT SQL for all participants."""
    lines = [
        "INSERT INTO participants "
        "(participant_code, pseudonym_id, ab_group, archetype_target)",
        "VALUES",
    ]
    value_rows = []
    for p in participants:
        arch = f"'{p['archetype_target']}'" if p["archetype_target"] else "NULL"
        value_rows.append(
            f"  ('{p['participant_code']}', '{p['pseudonym_id']}', "
            f"'{p['ab_group']}', {arch})"
        )
    lines.append(",\n".join(value_rows) + ";")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate participant codes")
    parser.add_argument("--n", type=int, default=120, help="Number of codes")
    parser.add_argument("--dry-run", action="store_true", help="Print only")
    parser.add_argument(
        "--output",
        type=str,
        default="data/field_study/participant_codes.csv",
    )
    args = parser.parse_args()

    # Generate unique codes
    codes: set[str] = set()
    while len(codes) < args.n:
        codes.add(generate_code())

    # Balanced A/B assignment: alternate persona/control
    participants: list[dict] = []
    code_list = sorted(codes)
    for i, code in enumerate(code_list):
        ab_group = "persona" if i % 2 == 0 else "control"
        archetype_target = (
            ARCHETYPES[i // 2 % len(ARCHETYPES)] if ab_group == "persona" else None
        )
        participants.append({
            "participant_code": code,
            "pseudonym_id": generate_pseudonym(code),
            "ab_group": ab_group,
            "archetype_target": archetype_target,
        })

    # Summary
    persona_n = sum(1 for p in participants if p["ab_group"] == "persona")
    control_n = sum(1 for p in participants if p["ab_group"] == "control")
    print(
        f"Generated {len(participants)} codes: "
        f"{persona_n} persona, {control_n} control"
    )

    # Write CSV
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["participant_code", "pseudonym_id", "ab_group", "archetype_target"]
    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(participants)
    print(f"Saved CSV to {output_path}")

    # Write SQL
    sql_path = output_path.with_suffix(".sql")
    sql = build_insert_sql(participants)
    sql_path.write_text(sql, encoding="utf-8")
    print(f"Saved SQL to {sql_path}")

    if args.dry_run:
        print("\n--- DRY RUN (first 10) ---")
        for p in participants[:10]:
            arch = p["archetype_target"] or "-"
            print(
                f"  {p['participant_code']}  {p['ab_group']:8s}  "
                f"{arch:12s}  {p['pseudonym_id']}"
            )
        return

    # Insert into Supabase
    try:
        from src.api.supabase_client import get_client

        client = get_client()
        for i in range(0, len(participants), 50):
            batch = participants[i : i + 50]
            client.table("participants").insert(batch).execute()
        print(f"Inserted {len(participants)} participants into Supabase")
    except Exception as e:
        print(f"Supabase insert failed: {e}", file=sys.stderr)
        print("Codes saved to CSV/SQL — you can import manually.")


if __name__ == "__main__":
    main()
