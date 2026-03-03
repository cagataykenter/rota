"""Summary table for field study results (Chapter 6, Table 6.1)."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from analysis.statistics._field_shared import COMMERCIAL_ITEMS, CUSTOM_ITEMS, cohens_d

# ---------------------------------------------------------------------------
# Summary table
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
