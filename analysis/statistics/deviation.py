"""Route deviation analysis (Chapter 6, Section 1)."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis.statistics._field_shared import COLORS, save_figure

# ---------------------------------------------------------------------------
# Deviation computation
# ---------------------------------------------------------------------------


def compute_deviation_scores(traces: pd.DataFrame) -> pd.DataFrame:
    """Compute deviation proxies per participant from GPS traces.

    Uses two proxies when raw waypoint matching is unavailable:
      - straightness_ratio: euclidean(start,end) / path_length
      - speed_cv: coefficient of variation of per-segment speeds

    Lower straightness and higher speed CV indicate more deviation.
    Combined deviation = (1 - straightness_ratio + speed_cv_norm) / 2.
    """
    grouped = traces.groupby("participant_id")
    records: list[dict] = []

    for pid, grp in grouped:
        grp = grp.sort_values("timestamp")
        lats = grp["lat"].values
        lons = grp["lon"].values

        path_len = _haversine_path_length(lats, lons)
        euclidean = _haversine(lats[0], lons[0], lats[-1], lons[-1])
        straightness = euclidean / path_len if path_len > 0 else 1.0

        speeds = _segment_speeds(lats, lons, grp["timestamp"].values)
        speed_cv = (
            np.std(speeds) / np.mean(speeds) if len(speeds) > 1 and np.mean(speeds) > 0 else 0.0
        )

        group = grp["group"].iloc[0]
        archetype = grp["archetype"].iloc[0] if "archetype" in grp.columns else "unknown"

        records.append(
            {
                "participant_id": pid,
                "group": group,
                "archetype": archetype,
                "straightness_ratio": straightness,
                "speed_cv": speed_cv,
            }
        )

    result = pd.DataFrame(records)
    max_cv = result["speed_cv"].max()
    result["speed_cv_norm"] = result["speed_cv"] / max_cv if max_cv > 0 else 0.0
    result["deviation"] = (1 - result["straightness_ratio"] + result["speed_cv_norm"]) / 2
    return result


def _haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Haversine distance in meters between two points."""
    R = 6_371_000
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlam = np.radians(lon2 - lon1)
    a = np.sin(dphi / 2) ** 2 + np.cos(phi1) * np.cos(phi2) * np.sin(dlam / 2) ** 2
    return float(R * 2 * np.arctan2(np.sqrt(a), np.sqrt(1 - a)))


def _haversine_path_length(lats: np.ndarray, lons: np.ndarray) -> float:
    """Total path length in meters along consecutive GPS points."""
    total = 0.0
    for i in range(len(lats) - 1):
        total += _haversine(lats[i], lons[i], lats[i + 1], lons[i + 1])
    return total


def _segment_speeds(
    lats: np.ndarray,
    lons: np.ndarray,
    timestamps: np.ndarray,
) -> np.ndarray:
    """Compute per-segment speeds (m/s) from GPS trace."""
    ts = pd.to_datetime(timestamps)
    speeds: list[float] = []
    for i in range(len(lats) - 1):
        dist = _haversine(lats[i], lons[i], lats[i + 1], lons[i + 1])
        dt = (ts[i + 1] - ts[i]).total_seconds()
        if dt > 0:
            speeds.append(dist / dt)
    return np.array(speeds) if speeds else np.array([0.0])


# ---------------------------------------------------------------------------
# Figure 6.1
# ---------------------------------------------------------------------------


def figure_6_1_deviation_boxplot(dev: pd.DataFrame) -> None:
    """Figure 6.1: Deviation scores by group (box plot)."""
    persona_dev = dev[dev["group"] == "persona"]["deviation"]
    control_dev = dev[dev["group"] == "control"]["deviation"]

    fig, ax = plt.subplots(figsize=(8, 6))
    fig.patch.set_facecolor("white")

    bp = ax.boxplot(
        [control_dev, persona_dev],
        tick_labels=["Control", "Persona"],
        patch_artist=True,
        widths=0.5,
        medianprops={"color": "black", "linewidth": 2},
        flierprops={"marker": "o", "markersize": 4, "alpha": 0.5},
    )
    for patch, color in zip(bp["boxes"], [COLORS["control"], COLORS["persona"]], strict=True):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)

    for i, data in enumerate([control_dev, persona_dev], 1):
        ax.scatter(i, data.mean(), color="black", marker="D", s=60, zorder=5)

    ax.set_ylabel("Deviation Score", fontsize=12)
    ax.set_title(
        "Route Deviation by Experimental Group",
        fontsize=14,
        fontweight="bold",
    )
    ax.grid(True, alpha=0.2, axis="y")

    save_figure("fig_6_1_deviation_boxplot.png")
