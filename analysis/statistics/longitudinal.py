"""Longitudinal study analysis: retention, engagement, trait stability.

Analyzes session event data to produce retention curves, engagement
metrics, and test-retest reliability of personality measurements.

Produces:
  - Figure: retention curve (D1, D3, D7, D14)
  - Figure: trait stability (ICC per trait)
  - Table: engagement summary
"""

from __future__ import annotations

import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import csv
from dataclasses import dataclass

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DEFAULT_LOG_DIR = Path("data/field_study/events")
DEFAULT_LOG_FILE = "session_events.csv"


@dataclass(frozen=True, slots=True)
class SessionEvent:
    """A single session event for longitudinal tracking."""

    session_id: str
    participant_id: str
    event_type: str
    timestamp: str
    page: str = ""
    metadata: str = ""


def load_events(log_dir: Path = DEFAULT_LOG_DIR) -> list[SessionEvent]:
    """Load all events from the CSV log."""
    log_path = log_dir / DEFAULT_LOG_FILE
    if not log_path.exists():
        return []
    events: list[SessionEvent] = []
    with open(log_path, newline="") as f:
        for row in csv.DictReader(f):
            events.append(
                SessionEvent(
                    session_id=row["session_id"],
                    participant_id=row["participant_id"],
                    event_type=row["event_type"],
                    timestamp=row["timestamp"],
                    page=row.get("page", ""),
                    metadata=row.get("metadata", ""),
                )
            )
    return events


FIGURES_DIR = Path("analysis/figures")
TABLES_DIR = Path("analysis/tables")

COLORS = {
    "retention": "#2980b9",
    "trait": "#e67e22",
    "grid": "#ecf0f1",
}


def _parse_timestamp(ts: str) -> datetime:
    """Parse ISO 8601 timestamp."""
    return datetime.fromisoformat(ts)


def analyze_retention(
    events: list[SessionEvent],
    windows: tuple[int, ...] = (1, 3, 7, 14),
) -> dict[str, float]:
    """Compute retention rates at specified day windows.

    Retention D_n = |participants active on day >= n| / |total participants|

    Returns:
        Dict with keys like "D1", "D3", etc. Values are ratios [0, 1].
    """
    if not events:
        return {f"D{d}": 0.0 for d in windows}

    # Group events by participant
    participant_days: dict[str, set[int]] = defaultdict(set)
    participant_first: dict[str, datetime] = {}

    for event in events:
        pid = event.participant_id
        ts = _parse_timestamp(event.timestamp)
        if pid not in participant_first:
            participant_first[pid] = ts
        day_offset = (ts - participant_first[pid]).days
        participant_days[pid].add(day_offset)

    total = len(participant_days)
    if total == 0:
        return {f"D{d}": 0.0 for d in windows}

    result: dict[str, float] = {}
    for window in windows:
        retained = sum(1 for days in participant_days.values() if max(days) >= window)
        result[f"D{window}"] = retained / total

    return result


def analyze_trait_stability(
    initial_scores: pd.DataFrame,
    repeat_scores: pd.DataFrame,
) -> dict[str, float]:
    """Compute ICC(2,1) test-retest reliability per trait.

    Uses a simplified one-way random model ICC approximation.

    Args:
        initial_scores: DataFrame with trait columns from first survey.
        repeat_scores: DataFrame with same columns from repeat survey.
            Must have same index/participant alignment.

    Returns:
        Dict mapping trait name to ICC value.
    """
    traits = [c for c in initial_scores.columns if c in repeat_scores.columns]
    result: dict[str, float] = {}

    for trait in traits:
        x = initial_scores[trait].values
        y = repeat_scores[trait].values

        if len(x) < 3 or len(y) < 3:
            result[trait] = 0.0
            continue

        n = len(x)
        grand_mean = (x.mean() + y.mean()) / 2
        bms = np.sum((((x + y) / 2) - grand_mean) ** 2) / (n - 1)  # between
        wms = np.sum((x - y) ** 2) / (2 * n)  # within
        k = 2  # number of raters/measurements

        if bms + (k - 1) * wms == 0:
            result[trait] = 0.0
        else:
            icc = (bms - wms) / (bms + (k - 1) * wms)
            result[trait] = float(np.clip(icc, -1.0, 1.0))

    return result


def figure_retention_curve(
    events: list[SessionEvent],
) -> None:
    """Plot retention curve showing D1-D14 rates."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    windows = (1, 3, 7, 14)
    retention = analyze_retention(events, windows)

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor("white")

    days = list(windows)
    rates = [retention[f"D{d}"] for d in days]

    ax.plot(days, rates, "o-", color=COLORS["retention"], linewidth=2, markersize=10)
    ax.fill_between(days, rates, alpha=0.1, color=COLORS["retention"])

    for d, r in zip(days, rates, strict=False):
        ax.annotate(
            f"{r:.0%}",
            (d, r),
            textcoords="offset points",
            xytext=(0, 12),
            ha="center",
            fontsize=11,
            fontweight="bold",
        )

    ax.set_xlabel("Days Since First Session", fontsize=12)
    ax.set_ylabel("Retention Rate", fontsize=12)
    ax.set_title("Participant Retention Curve", fontsize=14, fontweight="bold")
    ax.set_ylim(-0.05, 1.1)
    ax.set_xticks(days)
    ax.grid(True, alpha=0.2)

    plt.tight_layout()
    out = FIGURES_DIR / "retention_curve.png"
    plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
    print(f"  Saved: {out}")
    plt.close()


def figure_trait_stability(
    initial: pd.DataFrame,
    repeat: pd.DataFrame,
) -> None:
    """Bar chart of ICC per trait for test-retest reliability."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    icc = analyze_trait_stability(initial, repeat)

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor("white")

    traits = list(icc.keys())
    values = list(icc.values())

    bars = ax.bar(traits, values, color=COLORS["trait"], alpha=0.8, width=0.6)

    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height + 0.02,
            f"{height:.2f}",
            ha="center",
            fontsize=10,
            fontweight="bold",
        )

    # Reference lines
    ax.axhline(y=0.75, color="green", linestyle="--", alpha=0.5, label="Good (0.75)")
    ax.axhline(y=0.50, color="orange", linestyle="--", alpha=0.5, label="Moderate (0.50)")

    ax.set_ylabel("ICC(2,1)", fontsize=12)
    ax.set_title("Trait Test-Retest Reliability", fontsize=14, fontweight="bold")
    ax.set_ylim(-0.1, 1.1)
    ax.legend(loc="lower right")
    ax.grid(True, alpha=0.2, axis="y")
    plt.xticks(rotation=30, ha="right")

    plt.tight_layout()
    out = FIGURES_DIR / "trait_stability.png"
    plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
    print(f"  Saved: {out}")
    plt.close()


def table_engagement_summary(
    events: list[SessionEvent],
) -> Path:
    """Save engagement summary table to CSV."""
    TABLES_DIR.mkdir(parents=True, exist_ok=True)

    participants = {e.participant_id for e in events}
    sessions = {e.session_id for e in events}
    retention = analyze_retention(events)

    rows = [
        {"Metric": "Total Participants", "Value": len(participants)},
        {"Metric": "Total Sessions", "Value": len(sessions)},
        {"Metric": "Total Events", "Value": len(events)},
        {
            "Metric": "Avg Sessions/Participant",
            "Value": f"{len(sessions) / max(len(participants), 1):.1f}",
        },
    ]
    for key, val in retention.items():
        rows.append({"Metric": f"Retention {key}", "Value": f"{val:.1%}"})

    df = pd.DataFrame(rows)
    out = TABLES_DIR / "table_engagement_summary.csv"
    df.to_csv(out, index=False)
    print(f"  Saved: {out}")
    return out


def main() -> None:
    print("=" * 60)
    print("LONGITUDINAL ANALYSIS")
    print("=" * 60)

    print("\n[1/3] Loading events...")
    events = load_events()
    print(f"  Events: {len(events)}")

    if not events:
        print("  No events found. Run pilot app first.")
        return

    print("\n[2/3] Retention analysis...")
    retention = analyze_retention(events)
    for key, val in retention.items():
        print(f"  {key}: {val:.1%}")

    print("\n[3/3] Generating outputs...")
    table_engagement_summary(events)
    figure_retention_curve(events)

    print("\nDone.")


if __name__ == "__main__":
    main()
