#!/usr/bin/env python3
"""Field study analysis for Sprint 8.5 + Sprint 9.1 (Chapter 6).

Analyses:
  1. Route deviation (straightness ratio + speed variance proxies)
  2. SUS usability scores
  3. NPS by group and archetype
  4. Commercial viability (8 items)
  5. Custom satisfaction items (5 items)
  6. Summary table (Table 6.1)
  7. Cross-experiment synthesis: simulation vs field (Figure 6.6)

Inputs:  data/field_study/{gps_traces,post_survey}.csv
Outputs: analysis/figures/fig_6_{1..6}_*.png
         analysis/tables/table_6_{1,2}_*.csv
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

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


def _save_figure(filename: str) -> None:
    """Save current matplotlib figure and close it."""
    out = FIGURES_DIR / filename
    plt.tight_layout()
    plt.savefig(str(out), dpi=300, bbox_inches="tight", facecolor="white")
    print(f"  Saved: {out}")
    plt.close()


# ---------------------------------------------------------------------------
# 1. Route deviation analysis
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
    # Normalize speed_cv to [0, 1] for combination
    max_cv = result["speed_cv"].max()
    result["speed_cv_norm"] = result["speed_cv"] / max_cv if max_cv > 0 else 0.0
    result["deviation"] = (1 - result["straightness_ratio"] + result["speed_cv_norm"]) / 2
    return result


def _haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Haversine distance in meters between two points."""
    R = 6_371_000  # Earth radius in meters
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

    _save_figure("fig_6_1_deviation_boxplot.png")


# ---------------------------------------------------------------------------
# 2. SUS analysis
# ---------------------------------------------------------------------------


def compute_sus_scores(survey: pd.DataFrame) -> pd.DataFrame:
    """Compute SUS scores using the standard Brooke (1996) formula.

    Odd items (1,3,5,7,9): contribution = item_score - 1
    Even items (2,4,6,8,10): contribution = 5 - item_score
    SUS = sum_of_contributions * 2.5
    """
    result = survey[["participant_id", "group"]].copy()
    contributions = np.zeros(len(survey))

    for i in range(1, 11):
        col = f"sus_{i}"
        if i % 2 == 1:  # odd items
            contributions += survey[col].values - 1
        else:  # even items
            contributions += 5 - survey[col].values

    result["sus_score"] = contributions * 2.5
    return result


def figure_6_2_sus_violin(sus: pd.DataFrame) -> None:
    """Figure 6.2: SUS score distribution by group (violin plot)."""
    persona_sus = sus[sus["group"] == "persona"]["sus_score"].values
    control_sus = sus[sus["group"] == "control"]["sus_score"].values

    fig, ax = plt.subplots(figsize=(8, 6))
    fig.patch.set_facecolor("white")

    parts = ax.violinplot(
        [control_sus, persona_sus],
        positions=[1, 2],
        showmeans=True,
        showmedians=True,
    )

    for i, pc in enumerate(parts["bodies"]):
        color = COLORS["control"] if i == 0 else COLORS["persona"]
        pc.set_facecolor(color)
        pc.set_alpha(0.6)

    ax.set_xticks([1, 2])
    ax.set_xticklabels(["Control", "Persona"], fontsize=12)
    ax.set_ylabel("SUS Score", fontsize=12)
    ax.set_title(
        "System Usability Scale by Group",
        fontsize=14,
        fontweight="bold",
    )
    ax.axhline(y=68, color="gray", linestyle="--", alpha=0.5, label="Industry avg (68)")
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.2, axis="y")

    _save_figure("fig_6_2_sus_violin.png")


# ---------------------------------------------------------------------------
# 3. NPS analysis
# ---------------------------------------------------------------------------


def compute_nps(survey: pd.DataFrame) -> dict[str, float]:
    """Compute NPS = %Promoters (9-10) - %Detractors (0-6)."""
    results: dict[str, float] = {}
    for group in ["persona", "control"]:
        sub = survey[survey["group"] == group]["nps"]
        n = len(sub)
        if n == 0:
            results[group] = 0.0
            continue
        promoters = (sub >= 9).sum() / n * 100
        detractors = (sub <= 6).sum() / n * 100
        results[group] = promoters - detractors
    return results


def compute_nps_categories(survey: pd.DataFrame) -> pd.DataFrame:
    """Categorize NPS responses into promoter/passive/detractor."""
    result = survey[["participant_id", "group", "nps"]].copy()
    conditions = [
        result["nps"] >= 9,
        result["nps"] >= 7,
    ]
    choices = ["Promoter", "Passive"]
    result["nps_category"] = np.select(conditions, choices, default="Detractor")
    return result


def _nps_category_pcts(
    nps_cats: pd.DataFrame,
    group_key: str,
    category: str,
) -> float:
    """Percentage of a given NPS category within a group."""
    sub = nps_cats[nps_cats["group"] == group_key]
    n = len(sub)
    return (sub["nps_category"] == category).sum() / n * 100 if n > 0 else 0


def figure_6_3_nps_stacked(survey: pd.DataFrame) -> None:
    """Figure 6.3: NPS by group (stacked bar: promoter/passive/detractor)."""
    nps_cats = compute_nps_categories(survey)
    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor("white")

    groups = ["Control", "Persona"]
    cat_colors = {"Promoter": "#2ecc71", "Passive": "#f39c12", "Detractor": "#e74c3c"}

    bottoms = np.zeros(len(groups))
    for cat in ["Promoter", "Passive", "Detractor"]:
        pcts = [_nps_category_pcts(nps_cats, k, cat) for k in ["control", "persona"]]
        ax.bar(
            groups,
            pcts,
            bottom=bottoms,
            label=cat,
            color=cat_colors[cat],
            alpha=0.85,
            edgecolor="white",
            linewidth=0.5,
        )
        bottoms += np.array(pcts)

    ax.set_ylabel("Percentage (%)", fontsize=12)
    ax.set_title("Net Promoter Score by Group", fontsize=14, fontweight="bold")
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.2, axis="y")
    ax.set_axisbelow(True)

    nps_vals = compute_nps(survey)
    for i, g_key in enumerate(["control", "persona"]):
        ax.annotate(
            f"NPS: {nps_vals[g_key]:+.0f}",
            (i, 102),
            ha="center",
            fontsize=11,
            fontweight="bold",
        )

    _save_figure("fig_6_3_nps_stacked.png")


# ---------------------------------------------------------------------------
# 4. Commercial viability
# ---------------------------------------------------------------------------


def analyze_commercial(survey: pd.DataFrame) -> pd.DataFrame:
    """Descriptive statistics for 8 commercial viability items."""
    rows: list[dict] = []
    for i, label in enumerate(COMMERCIAL_LABELS, 1):
        col = f"commercial_{i}"
        vals = survey[col]
        rows.append(
            {
                "Item": label,
                "Mean": round(vals.mean(), 2),
                "SD": round(vals.std(), 2),
                "Median": vals.median(),
            }
        )
    return pd.DataFrame(rows)


def figure_6_4_commercial_radar(survey: pd.DataFrame) -> None:
    """Figure 6.4: Commercial viability radar by archetype."""
    fig, ax = plt.subplots(figsize=(9, 9), subplot_kw={"projection": "polar"})
    fig.patch.set_facecolor("white")

    n_items = len(COMMERCIAL_ITEMS)
    angles = np.linspace(0, 2 * np.pi, n_items, endpoint=False).tolist()
    angles += angles[:1]

    archetypes = [a for a in ARCHETYPE_LABELS if a in survey["archetype"].values]
    if not archetypes:
        archetypes = survey["archetype"].dropna().unique().tolist()

    for i, arch in enumerate(archetypes):
        sub = survey[survey["archetype"] == arch]
        means = [sub[c].mean() for c in COMMERCIAL_ITEMS]
        means += means[:1]
        color = CLUSTER_COLORS[i % len(CLUSTER_COLORS)]
        ax.fill(angles, means, alpha=0.12, color=color)
        ax.plot(angles, means, linewidth=2, color=color, label=arch)

    short_labels = [lbl.replace(" ", "\n") if len(lbl) > 10 else lbl for lbl in COMMERCIAL_LABELS]
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(short_labels, fontsize=9, fontweight="bold")
    ax.set_ylim(0, 5)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(["1", "2", "3", "4", "5"], fontsize=9, color="gray")
    ax.set_title(
        "Commercial Viability by Persona Archetype",
        fontsize=13,
        fontweight="bold",
        pad=25,
    )
    ax.legend(loc="upper right", bbox_to_anchor=(1.4, 1.1), fontsize=9)

    _save_figure("fig_6_4_commercial_radar.png")


# ---------------------------------------------------------------------------
# 5. Satisfaction items
# ---------------------------------------------------------------------------


def _grouped_bar_stats(
    survey: pd.DataFrame,
    items: list[str],
    group: str,
) -> tuple[list[float], list[float]]:
    """Compute means and SEMs for a list of survey items within a group."""
    sub = survey[survey["group"] == group]
    return [sub[c].mean() for c in items], [sub[c].sem() for c in items]


def figure_6_5_satisfaction_bars(survey: pd.DataFrame) -> None:
    """Figure 6.5: Custom satisfaction items comparison (grouped bar)."""
    fig, ax = plt.subplots(figsize=(12, 6))
    fig.patch.set_facecolor("white")

    x = np.arange(len(CUSTOM_ITEMS))
    width = 0.35

    ctrl_means, ctrl_sems = _grouped_bar_stats(survey, CUSTOM_ITEMS, "control")
    pers_means, pers_sems = _grouped_bar_stats(survey, CUSTOM_ITEMS, "persona")

    ax.bar(
        x - width / 2,
        ctrl_means,
        width,
        yerr=ctrl_sems,
        capsize=4,
        label="Control",
        color=COLORS["control"],
        alpha=0.85,
    )
    ax.bar(
        x + width / 2,
        pers_means,
        width,
        yerr=pers_sems,
        capsize=4,
        label="Persona",
        color=COLORS["persona"],
        alpha=0.85,
    )

    ax.set_xticks(x)
    ax.set_xticklabels(CUSTOM_LABELS, fontsize=10, rotation=15, ha="right")
    ax.set_ylabel("Mean Rating (1-5)", fontsize=12)
    ax.set_title("Satisfaction Items by Group", fontsize=14, fontweight="bold")
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.2, axis="y")
    ax.set_axisbelow(True)
    ax.set_ylim(0, 5.5)

    _save_figure("fig_6_5_satisfaction_bars.png")


# ---------------------------------------------------------------------------
# 6. Summary table (Table 6.1)
# ---------------------------------------------------------------------------


def build_summary_table(
    dev: pd.DataFrame,
    sus: pd.DataFrame,
    survey: pd.DataFrame,
) -> pd.DataFrame:
    """Build Table 6.1: Field study results summary."""
    rows: list[dict] = []

    # Deviation: Mann-Whitney U
    p_dev = dev[dev["group"] == "persona"]["deviation"].values
    c_dev = dev[dev["group"] == "control"]["deviation"].values
    u, p = stats.mannwhitneyu(p_dev, c_dev, alternative="two-sided")
    d = cohens_d(c_dev, p_dev)
    rows.append(_summary_row("Deviation Score", c_dev, p_dev, f"U={u:.1f}", p, d))

    # SUS: independent t-test
    p_sus = sus[sus["group"] == "persona"]["sus_score"].values
    c_sus = sus[sus["group"] == "control"]["sus_score"].values
    t, p = stats.ttest_ind(p_sus, c_sus, equal_var=False)
    d = cohens_d(c_sus, p_sus)
    rows.append(_summary_row("SUS Score", c_sus, p_sus, f"t={t:.3f}", p, d))

    # NPS: Mann-Whitney on raw scores
    p_nps = survey[survey["group"] == "persona"]["nps"].values
    c_nps = survey[survey["group"] == "control"]["nps"].values
    u, p = stats.mannwhitneyu(p_nps, c_nps, alternative="two-sided")
    d = cohens_d(c_nps, p_nps)
    rows.append(_summary_row("NPS Raw Score", c_nps, p_nps, f"U={u:.1f}", p, d))

    # Satisfaction mean
    p_sat = survey[survey["group"] == "persona"][CUSTOM_ITEMS].mean(axis=1).values
    c_sat = survey[survey["group"] == "control"][CUSTOM_ITEMS].mean(axis=1).values
    t, p = stats.ttest_ind(p_sat, c_sat, equal_var=False)
    d = cohens_d(c_sat, p_sat)
    rows.append(_summary_row("Satisfaction (mean)", c_sat, p_sat, f"t={t:.3f}", p, d))

    # Commercial mean
    p_com = survey[survey["group"] == "persona"][COMMERCIAL_ITEMS].mean(axis=1).values
    c_com = survey[survey["group"] == "control"][COMMERCIAL_ITEMS].mean(axis=1).values
    t, p = stats.ttest_ind(p_com, c_com, equal_var=False)
    d = cohens_d(c_com, p_com)
    rows.append(_summary_row("Commercial (mean)", c_com, p_com, f"t={t:.3f}", p, d))

    return pd.DataFrame(rows)


def _summary_row(
    metric: str,
    control: np.ndarray,
    persona: np.ndarray,
    stat_label: str,
    p_val: float,
    d: float,
) -> dict:
    """Build one row of the summary table."""
    sig = "***" if p_val < 0.001 else "**" if p_val < 0.01 else "*" if p_val < 0.05 else "ns"
    return {
        "Metric": metric,
        "Control": f"{control.mean():.2f} +/- {control.std():.2f}",
        "Persona": f"{persona.mean():.2f} +/- {persona.std():.2f}",
        "Test Statistic": stat_label,
        "p-value": f"{p_val:.6f}",
        "Effect Size (d)": f"{d:.3f}",
        "Sig": sig,
    }


# ---------------------------------------------------------------------------
# 7. Cross-experiment synthesis (Sprint 9.2)
# ---------------------------------------------------------------------------


def _load_sim_archetype_alignment() -> pd.Series | None:
    """Load simulation alignment means per archetype, or None if unavailable."""
    sim_path = SIM_OUTPUT_DIR / "agent_results.csv"
    if not sim_path.exists():
        print("  [SKIP] fig_6_6: simulation output not found")
        return None

    sim = pd.read_csv(sim_path)
    sim_persona = sim[sim["condition"] == "persona"]

    if "cluster_label" not in sim_persona.columns:
        print("  [SKIP] fig_6_6: no cluster_label in simulation data")
        return None

    return sim_persona.groupby("cluster_label")["avg_alignment"].mean()


def _plot_sim_vs_field_scatter(
    ax: plt.Axes,
    common: list[str],
    sim_vals: np.ndarray,
    field_vals: np.ndarray,
    r: float,
    p: float,
) -> None:
    """Draw scatter points, trend line, and labels on axis."""
    for i, arch in enumerate(common):
        color = CLUSTER_COLORS[i % len(CLUSTER_COLORS)]
        ax.scatter(sim_vals[i], field_vals[i], s=120, color=color, zorder=5)
        ax.annotate(
            arch,
            (sim_vals[i], field_vals[i]),
            textcoords="offset points",
            xytext=(8, 8),
            fontsize=9,
        )

    z = np.polyfit(sim_vals, field_vals, 1)
    x_line = np.linspace(sim_vals.min(), sim_vals.max(), 100)
    ax.plot(x_line, np.polyval(z, x_line), "--", color="gray", alpha=0.6)

    ax.set_xlabel("Simulation Alignment Score", fontsize=12)
    ax.set_ylabel("Field Deviation Score", fontsize=12)
    ax.set_title(
        f"Simulation vs Field Study (r={r:.3f}, p={p:.4f})",
        fontsize=14,
        fontweight="bold",
    )
    ax.grid(True, alpha=0.2)


def figure_6_6_sim_vs_field(dev: pd.DataFrame) -> None:
    """Figure 6.6: Simulation alignment vs field deviation scatter."""
    sim_by_arch = _load_sim_archetype_alignment()
    if sim_by_arch is None:
        return

    field_by_arch = dev.groupby("archetype")["deviation"].mean()
    common = sorted(set(sim_by_arch.index) & set(field_by_arch.index))
    if len(common) < 3:
        print(f"  [SKIP] fig_6_6: only {len(common)} common archetypes")
        return

    sim_vals = np.array([sim_by_arch[a] for a in common])
    field_vals = np.array([field_by_arch[a] for a in common])
    r, p = stats.pearsonr(sim_vals, field_vals)

    fig, ax = plt.subplots(figsize=(8, 7))
    fig.patch.set_facecolor("white")
    _plot_sim_vs_field_scatter(ax, common, sim_vals, field_vals, r, p)
    _save_figure("fig_6_6_sim_vs_field.png")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def _print_deviation_results(dev: pd.DataFrame) -> None:
    """Print deviation analysis results to stdout."""
    p_dev = dev[dev["group"] == "persona"]["deviation"]
    c_dev = dev[dev["group"] == "control"]["deviation"]
    u, p = stats.mannwhitneyu(p_dev, c_dev, alternative="two-sided")
    print(f"  Persona deviation: {p_dev.mean():.3f} +/- {p_dev.std():.3f}")
    print(f"  Control deviation: {c_dev.mean():.3f} +/- {c_dev.std():.3f}")
    print(f"  Mann-Whitney U={u:.1f}, p={p:.6f}")


def _print_sus_results(sus: pd.DataFrame) -> None:
    """Print SUS analysis results to stdout."""
    p_sus = sus[sus["group"] == "persona"]["sus_score"]
    c_sus = sus[sus["group"] == "control"]["sus_score"]
    t, p_val = stats.ttest_ind(p_sus, c_sus, equal_var=False)
    print(f"  Persona SUS: {p_sus.mean():.1f} +/- {p_sus.std():.1f}")
    print(f"  Control SUS: {c_sus.mean():.1f} +/- {c_sus.std():.1f}")
    print(f"  t={t:.3f}, p={p_val:.6f}")


def _print_nps_by_archetype(survey: pd.DataFrame) -> None:
    """Print NPS breakdown by archetype to stdout."""
    nps = compute_nps(survey)
    for group, score in nps.items():
        print(f"  {group}: NPS = {score:+.1f}")

    if "archetype" not in survey.columns:
        return
    print("  NPS by archetype:")
    for arch in survey["archetype"].dropna().unique():
        sub = survey[survey["archetype"] == arch]
        n = len(sub)
        prom = (sub["nps"] >= 9).sum() / n * 100
        detr = (sub["nps"] <= 6).sum() / n * 100
        print(f"    {arch}: NPS = {prom - detr:+.0f} (n={n})")


def _save_commercial_table(survey: pd.DataFrame) -> None:
    """Compute, print, and save commercial viability table."""
    comm_table = analyze_commercial(survey)
    print(comm_table.to_string(index=False))
    comm_table.to_csv(TABLES_DIR / "table_6_2_commercial.csv", index=False)
    print(f"  Saved: {TABLES_DIR / 'table_6_2_commercial.csv'}")


def _save_summary_table(
    dev: pd.DataFrame,
    sus: pd.DataFrame,
    survey: pd.DataFrame,
) -> pd.DataFrame:
    """Build, print, save, and return the summary table."""
    summary = build_summary_table(dev, sus, survey)
    print(summary.to_string(index=False))
    summary.to_csv(TABLES_DIR / "table_6_1_field_results.csv", index=False)
    print(f"  Saved: {TABLES_DIR / 'table_6_1_field_results.csv'}")
    return summary


def _print_satisfaction_items(survey: pd.DataFrame) -> None:
    """Print per-item satisfaction comparison to stdout."""
    for i, label in enumerate(CUSTOM_LABELS):
        col = CUSTOM_ITEMS[i]
        ctrl_m = survey[survey["group"] == "control"][col].mean()
        pers_m = survey[survey["group"] == "persona"][col].mean()
        print(f"  {label}: Control={ctrl_m:.2f}, Persona={pers_m:.2f}")


def main() -> None:
    print("=" * 70)
    print("FIELD STUDY ANALYSIS (Chapter 6)")
    print("=" * 70)
    ensure_dirs()

    print("\n[1/8] Loading data...")
    traces = load_gps_traces()
    survey = load_post_survey()
    print(f"  GPS traces: {len(traces):,} rows")
    print(f"  Post-survey: {len(survey)} participants")

    print("\n[2/8] Route deviation analysis...")
    dev = compute_deviation_scores(traces)
    _print_deviation_results(dev)
    figure_6_1_deviation_boxplot(dev)

    print("\n[3/8] SUS analysis...")
    sus = compute_sus_scores(survey)
    _print_sus_results(sus)
    figure_6_2_sus_violin(sus)

    print("\n[4/8] NPS analysis...")
    _print_nps_by_archetype(survey)
    figure_6_3_nps_stacked(survey)

    print("\n[5/8] Commercial viability analysis...")
    _save_commercial_table(survey)
    figure_6_4_commercial_radar(survey)

    print("\n[6/8] Satisfaction items...")
    _print_satisfaction_items(survey)
    figure_6_5_satisfaction_bars(survey)

    print("\n[7/8] Building summary table (Table 6.1)...")
    summary = _save_summary_table(dev, sus, survey)

    print("\n[8/8] Cross-experiment synthesis (simulation vs field)...")
    figure_6_6_sim_vs_field(dev)

    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    sig_count = (summary["Sig"] != "ns").sum()
    print(f"  Significant tests: {sig_count}/{len(summary)} (alpha=0.05)")
    print(f"  Figures: 6 saved to {FIGURES_DIR}/")
    print(f"  Tables: 2 saved to {TABLES_DIR}/")
    print("\nDone.")


if __name__ == "__main__":
    main()
