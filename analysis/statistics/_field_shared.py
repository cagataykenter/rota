"""Shared constants, paths, and helpers for field study analysis."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "field_study"
SIM_OUTPUT_DIR = PROJECT_ROOT / "simulation" / "output"
FIGURES_DIR = PROJECT_ROOT / "analysis" / "figures"
TABLES_DIR = PROJECT_ROOT / "analysis" / "tables"

# ---------------------------------------------------------------------------
# Style constants
# ---------------------------------------------------------------------------

COLORS = {"persona": "#e74c3c", "control": "#3498db"}
CLUSTER_COLORS = ["#e74c3c", "#2ecc71", "#3498db", "#f39c12", "#9b59b6"]
ARCHETYPE_LABELS = [
    "Efficient Commuter",
    "Explorer",
    "Anxious Walker",
    "Social Navigator",
    "Eco-Conscious",
]
SUS_ITEMS = [f"sus_{i}" for i in range(1, 11)]
COMMERCIAL_ITEMS = [f"commercial_{i}" for i in range(1, 9)]
CUSTOM_ITEMS = [f"custom_{i}" for i in range(1, 6)]
CUSTOM_LABELS = [
    "Route felt personalized",
    "Would use daily",
    "Felt safe on route",
    "Route was enjoyable",
    "Preferred over default maps",
]
COMMERCIAL_LABELS = [
    "Willingness to pay",
    "Ad-supported model",
    "Premium features",
    "Campus partnership",
    "Transit integration",
    "Health tracking",
    "Social features",
    "Gamification",
]


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------


def _load_participants() -> pd.DataFrame:
    """Load participant roster with group and archetype."""
    df = pd.read_csv(DATA_DIR / "participants.csv")
    df = df.rename(columns={"ab_group": "group"})
    return df


def load_gps_traces() -> pd.DataFrame:
    """Load GPS trace data, merged with participant group/archetype."""
    traces = pd.read_csv(DATA_DIR / "gps_traces.csv")
    parts = _load_participants()[["participant_id", "group", "archetype"]]
    return traces.merge(parts, on="participant_id", how="left")


def load_post_survey() -> pd.DataFrame:
    """Load post-study survey, merged with participant group/archetype."""
    survey = pd.read_csv(DATA_DIR / "post_survey.csv")
    parts = _load_participants()[["participant_id", "group", "archetype"]]
    return survey.merge(parts, on="participant_id", how="left")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def cohens_d(a: np.ndarray, b: np.ndarray) -> float:
    """Pooled-variance Cohen's d effect size."""
    n1, n2 = len(a), len(b)
    var1, var2 = a.var(ddof=1), b.var(ddof=1)
    pooled = np.sqrt(((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2))
    if pooled == 0:
        return 0.0
    return float((b.mean() - a.mean()) / pooled)


def ensure_dirs() -> None:
    """Create output directories if they do not exist."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)


def save_figure(filename: str) -> None:
    """Save current matplotlib figure and close it."""
    out = FIGURES_DIR / filename
    plt.tight_layout()
    plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
    print(f"  Saved: {out}")
    plt.close()
