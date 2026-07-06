#!/usr/bin/env python3
"""Trait-mode correlation analysis: validate delta matrix with real data.

Computes Spearman correlations between OCEAN+SS traits and mode preferences
from Phase 1 survey data, then compares sign patterns against the
hypothesized delta matrix.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

CSV_PATH = PROJECT_ROOT / (
    "Kampüs Yürüyüş Tercihleri Araştırması _ Campus Walking Preferences "
    "Study  (Yanıtlar) - Form Yanıtları 1.csv"
)
OUTPUT_DIR = PROJECT_ROOT / "analysis" / "figures"

TRAITS = ["O", "C", "E", "A", "N", "SS"]
TRAIT_LABELS = [
    "Openness",
    "Conscientiousness",
    "Extraversion",
    "Agreeableness",
    "Neuroticism",
    "Sensation\nSeeking",
]
MODES = ["walk", "shuttle", "bicycle", "scooter"]
MODE_LABELS = ["Walking", "Shuttle", "Bicycle", "E-Scooter"]

# Hypothesized delta matrix signs (from persona.py _DEFAULT_DELTA)
# Rows: walk, bicycle, scooter, shuttle, car → we only have 4 modes in survey
# Cols: O, C, E, A, N, SS
DELTA_SIGNS = {
    "walk": [+1, +1, -1, +1, +1, -1],
    "bicycle": [+1, -1, +1, 0, -1, +1],
    "scooter": [+1, -1, +1, -1, -1, +1],
    "shuttle": [-1, +1, -1, +1, +1, -1],
}


def load_data(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Load trait scores and mode preferences from CSV."""
    with open(path, encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)
        rows = list(reader)

    traits_data = []
    modes_data = []

    for row in rows:
        tipi = [int(row[6 + j]) for j in range(10)]
        ocean = _score_tipi(tipi)
        ss1, ss2 = int(row[16]), int(row[17])
        ss = ((ss1 + ss2) / 2 - 1) / 6

        traits_data.append(
            [
                ocean["O"],
                ocean["C"],
                ocean["E"],
                ocean["A"],
                ocean["N"],
                ss,
            ]
        )
        modes_data.append(
            [
                int(row[18]),  # walk
                int(row[19]),  # shuttle
                int(row[20]),  # bicycle
                int(row[21]),  # scooter
            ]
        )

    return np.array(traits_data), np.array(modes_data)


def _score_tipi(items: list[int]) -> dict[str, float]:
    raw = {
        "E": (items[0] + (8 - items[5])) / 2,
        "A": ((8 - items[1]) + items[6]) / 2,
        "C": (items[2] + (8 - items[7])) / 2,
        "N": (items[3] + (8 - items[8])) / 2,
        "O": (items[4] + (8 - items[9])) / 2,
    }
    return {k: (v - 1) / 6 for k, v in raw.items()}


def compute_correlations(
    traits: np.ndarray,
    modes: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute Spearman correlation matrix (4 modes x 6 traits)."""
    n_modes = modes.shape[1]
    n_traits = traits.shape[1]
    rho = np.zeros((n_modes, n_traits))
    pval = np.zeros((n_modes, n_traits))

    for m in range(n_modes):
        for t in range(n_traits):
            r, p = stats.spearmanr(modes[:, m], traits[:, t])
            rho[m, t] = r
            pval[m, t] = p

    return rho, pval


def compute_bootstrap_ci(
    traits: np.ndarray,
    modes: np.ndarray,
    n_boot: int = 10000,
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray]:
    """Bootstrap 95% CI for each Spearman correlation."""
    rng = np.random.default_rng(seed)
    n = traits.shape[0]
    n_modes = modes.shape[1]
    n_traits = traits.shape[1]

    boot_rhos = np.zeros((n_boot, n_modes, n_traits))

    for b in range(n_boot):
        idx = rng.choice(n, size=n, replace=True)
        t_boot = traits[idx]
        m_boot = modes[idx]
        for m in range(n_modes):
            for t in range(n_traits):
                r, _ = stats.spearmanr(m_boot[:, m], t_boot[:, t])
                boot_rhos[b, m, t] = r

    ci_lo = np.percentile(boot_rhos, 2.5, axis=0)
    ci_hi = np.percentile(boot_rhos, 97.5, axis=0)
    return ci_lo, ci_hi


def validate_delta_signs(
    rho: np.ndarray,
    pval: np.ndarray,
) -> dict:
    """Compare empirical correlation signs with delta hypotheses."""
    results = []
    total = 0
    confirmed = 0
    sig_confirmed = 0

    for m_idx, mode in enumerate(MODES):
        hyp_signs = DELTA_SIGNS[mode]
        for t_idx, trait in enumerate(TRAITS):
            hyp = hyp_signs[t_idx]
            if hyp == 0:
                continue  # no hypothesis
            total += 1
            emp_rho = rho[m_idx, t_idx]
            emp_p = pval[m_idx, t_idx]
            match = (hyp > 0 and emp_rho > 0) or (hyp < 0 and emp_rho < 0)
            if match:
                confirmed += 1
                if emp_p < 0.10:
                    sig_confirmed += 1
            results.append(
                {
                    "mode": mode,
                    "trait": trait,
                    "hypothesized": "+" if hyp > 0 else "-",
                    "empirical_rho": emp_rho,
                    "p_value": emp_p,
                    "match": match,
                    "significant": emp_p < 0.05,
                }
            )

    return {
        "details": results,
        "total_hypotheses": total,
        "confirmed": confirmed,
        "confirmation_rate": confirmed / total if total > 0 else 0,
        "sig_confirmed": sig_confirmed,
    }


def fig_correlation_heatmap(
    rho: np.ndarray,
    pval: np.ndarray,
) -> None:
    """Annotated heatmap: Spearman rho with significance markers."""
    fig, ax = plt.subplots(figsize=(10, 5))

    im = ax.imshow(rho, cmap="RdBu_r", vmin=-0.6, vmax=0.6, aspect="auto")

    for m in range(len(MODES)):
        for t in range(len(TRAITS)):
            r = rho[m, t]
            p = pval[m, t]
            sig = (
                "***"
                if p < 0.001
                else ("**" if p < 0.01 else ("*" if p < 0.05 else ("†" if p < 0.10 else "")))
            )
            # Check delta match
            hyp = DELTA_SIGNS[MODES[m]][t]
            match_marker = ""
            if hyp != 0:
                match = (hyp > 0 and r > 0) or (hyp < 0 and r < 0)
                match_marker = " ✓" if match else " ✗"

            ax.text(
                t,
                m,
                f"{r:.2f}{sig}{match_marker}",
                ha="center",
                va="center",
                fontsize=9,
                color="white" if abs(r) > 0.35 else "black",
            )

    ax.set_xticks(range(len(TRAITS)))
    ax.set_xticklabels(TRAIT_LABELS, fontsize=10)
    ax.set_yticks(range(len(MODES)))
    ax.set_yticklabels(MODE_LABELS, fontsize=10)

    cbar = fig.colorbar(im, ax=ax, shrink=0.8)
    cbar.set_label("Spearman ρ", fontsize=10)

    ax.set_title(
        "Trait-Mode Correlations (n=26) with Delta Matrix Validation\n"
        "✓ = sign matches hypothesis  ✗ = sign contradicts  "
        "†p<.10  *p<.05  **p<.01",
        fontsize=11,
    )

    plt.tight_layout()
    path = OUTPUT_DIR / "fig_trait_mode_correlation_heatmap.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


def fig_delta_validation(validation: dict) -> None:
    """Bar chart showing hypothesis confirmation rate."""
    details = validation["details"]
    modes_in_order = ["walk", "shuttle", "bicycle", "scooter"]
    mode_labels = {
        "walk": "Walking",
        "shuttle": "Shuttle",
        "bicycle": "Bicycle",
        "scooter": "E-Scooter",
    }

    fig, ax = plt.subplots(figsize=(9, 5))

    per_mode: dict[str, list] = {m: [] for m in modes_in_order}
    for d in details:
        per_mode[d["mode"]].append(d)

    x_positions = []
    colors = []
    labels = []
    pos = 0

    for mode in modes_in_order:
        entries = per_mode[mode]
        for e in entries:
            x_positions.append(pos)
            r = e["empirical_rho"]
            match = e["match"]
            colors.append("#4CAF50" if match else "#F44336")
            hyp = e["hypothesized"]
            labels.append(f"{e['trait']}\n({hyp})")
            ax.bar(pos, r, color=colors[-1], edgecolor="white", width=0.7)
            sig = "*" if e["significant"] else ""
            ax.text(
                pos,
                r + (0.02 if r >= 0 else -0.04),
                sig,
                ha="center",
                fontsize=10,
                fontweight="bold",
            )
            pos += 1
        pos += 0.5  # gap between modes

    # Mode labels
    mode_centers = []
    pos = 0
    for mode in modes_in_order:
        n_entries = len(per_mode[mode])
        center = pos + (n_entries - 1) / 2
        mode_centers.append((center, mode_labels[mode]))
        pos += n_entries + 0.5

    ax.set_xticks([c for c, _ in mode_centers])
    ax.set_xticklabels([l for _, l in mode_centers], fontsize=11, fontweight="bold")

    rate = validation["confirmation_rate"]
    ax.set_title(
        f"Delta Matrix Hypothesis Validation (n=26)\n"
        f"Sign match: {validation['confirmed']}/{validation['total_hypotheses']}"
        f" ({rate:.0%})  |  Green = confirmed, Red = contradicted",
        fontsize=11,
    )
    ax.set_ylabel("Spearman ρ")
    ax.axhline(0, color="gray", linewidth=0.5)
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    path = OUTPUT_DIR / "fig_delta_validation.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


def print_results(
    rho: np.ndarray,
    pval: np.ndarray,
    ci_lo: np.ndarray,
    ci_hi: np.ndarray,
    validation: dict,
) -> None:
    """Print full results table."""
    print("\n" + "=" * 80)
    print("TRAIT-MODE SPEARMAN CORRELATIONS (n=26)")
    print("=" * 80)
    print(
        f"{'Mode':<12s} {'Trait':<8s} {'ρ':>6s} {'p':>8s} {'95% CI':>16s} {'Hyp':>5s} {'Match':>6s}"
    )
    print("-" * 80)

    for d in validation["details"]:
        m_idx = MODES.index(d["mode"])
        t_idx = TRAITS.index(d["trait"])
        ci = f"[{ci_lo[m_idx, t_idx]:+.3f}, {ci_hi[m_idx, t_idx]:+.3f}]"
        sig = (
            "***"
            if d["p_value"] < 0.001
            else (
                "**"
                if d["p_value"] < 0.01
                else ("*" if d["p_value"] < 0.05 else ("†" if d["p_value"] < 0.10 else ""))
            )
        )
        match = "✓" if d["match"] else "✗"
        print(
            f"  {d['mode']:<12s} {d['trait']:<8s} {d['empirical_rho']:+6.3f} "
            f"{d['p_value']:8.4f}{sig:>3s} {ci:>16s} "
            f"{d['hypothesized']:>5s} {match:>6s}"
        )

    print("=" * 80)
    v = validation
    print(f"  Sign match: {v['confirmed']}/{v['total_hypotheses']} ({v['confirmation_rate']:.0%})")
    print(f"  Significant + matched: {v['sig_confirmed']}")
    print("=" * 80)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading Phase 1 data...")
    traits, modes = load_data(CSV_PATH)
    print(f"  n={len(traits)} respondents, {traits.shape[1]} traits, {modes.shape[1]} modes")

    print("\nComputing Spearman correlations...")
    rho, pval = compute_correlations(traits, modes)

    print("Computing bootstrap 95% CIs (10,000 resamples)...")
    ci_lo, ci_hi = compute_bootstrap_ci(traits, modes)

    print("Validating delta matrix hypotheses...")
    validation = validate_delta_signs(rho, pval)

    print_results(rho, pval, ci_lo, ci_hi, validation)

    print("\nGenerating figures...")
    fig_correlation_heatmap(rho, pval)
    fig_delta_validation(validation)


if __name__ == "__main__":
    main()
