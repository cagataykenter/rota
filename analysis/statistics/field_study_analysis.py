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

import pandas as pd
from scipy import stats

from analysis.statistics._field_shared import (
    CUSTOM_ITEMS,
    CUSTOM_LABELS,
    TABLES_DIR,
    ensure_dirs,
    load_gps_traces,
    load_post_survey,
)
from analysis.statistics.commercial import analyze_commercial, figure_6_4_commercial_radar
from analysis.statistics.deviation import compute_deviation_scores, figure_6_1_deviation_boxplot
from analysis.statistics.nps import compute_nps, figure_6_3_nps_stacked
from analysis.statistics.satisfaction import figure_6_5_satisfaction_bars
from analysis.statistics.summary import build_summary_table
from analysis.statistics.sus import compute_sus_scores, figure_6_2_sus_violin
from analysis.statistics.synthesis import figure_6_6_sim_vs_field

# ---------------------------------------------------------------------------
# Print helpers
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


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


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
    print("  Figures: 6 saved to analysis/figures/")
    print("  Tables: 2 saved to analysis/tables/")
    print("\nDone.")


if __name__ == "__main__":
    main()
