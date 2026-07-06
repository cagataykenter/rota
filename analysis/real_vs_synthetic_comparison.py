#!/usr/bin/env python3
"""Compare real Phase 1 survey data with synthetic persona distributions.

Generates figures and statistics comparing:
1. Trait distributions (real vs synthetic vs Turkish norms)
2. Archetype distributions
3. Mode preferences (real survey vs simulation outcomes)
4. Trait correlation structure
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.core.classifier import PersonaClassifier
from src.core.persona import (
    TURKISH_NORMS_MEANS,
    TURKISH_NORMS_STDS,
    PersonaProfile,
    generate_synthetic_personas,
)

CSV_PATH = PROJECT_ROOT / (
    "Kampüs Yürüyüş Tercihleri Araştırması _ Campus Walking Preferences "
    "Study  (Yanıtlar) - Form Yanıtları 1.csv"
)
OUTPUT_DIR = PROJECT_ROOT / "analysis" / "figures"
TRAITS = ["O", "C", "E", "A", "N", "SS"]
TRAIT_NAMES = [
    "Openness",
    "Conscientiousness",
    "Extraversion",
    "Agreeableness",
    "Neuroticism",
    "Sensation Seeking",
]


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------


def load_real_data(path: Path) -> dict:
    """Load and score Phase 1 CSV."""
    with open(path, encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)  # skip header
        rows = list(reader)

    participants = []
    for row in rows:
        tipi = [int(row[6 + j]) for j in range(10)]
        ocean = _score_tipi(tipi)
        ss1, ss2 = int(row[16]), int(row[17])
        ss = ((ss1 + ss2) / 2 - 1) / 6

        modes = {
            "walk": int(row[18]),
            "shuttle": int(row[19]),
            "bicycle": int(row[20]),
            "scooter": int(row[21]),
        }

        participants.append(
            {
                **ocean,
                "SS": ss,
                "modes": modes,
            }
        )

    return {"participants": participants, "n": len(participants)}


def _score_tipi(items: list[int]) -> dict[str, float]:
    """TIPI-TR scoring → 0-1 normalized traits."""
    raw = {
        "E": (items[0] + (8 - items[5])) / 2,
        "A": ((8 - items[1]) + items[6]) / 2,
        "C": (items[2] + (8 - items[7])) / 2,
        "N": (items[3] + (8 - items[8])) / 2,
        "O": (items[4] + (8 - items[9])) / 2,
    }
    return {k: (v - 1) / 6 for k, v in raw.items()}


def load_synthetic_data(n: int = 2000, seed: int = 42) -> dict:
    """Generate synthetic personas with Turkish norms."""
    rng = np.random.default_rng(seed)
    personas = generate_synthetic_personas(n, rng=rng, norms="turkish")

    participants = []
    for p in personas:
        participants.append(
            {
                "O": p.openness,
                "C": p.conscientiousness,
                "E": p.extraversion,
                "A": p.agreeableness,
                "N": p.neuroticism,
                "SS": p.sensation_seeking,
            }
        )
    return {"participants": participants, "n": len(participants)}


# ---------------------------------------------------------------------------
# Figure 1: Trait distribution comparison
# ---------------------------------------------------------------------------


def fig_trait_distributions(real: dict, synth: dict) -> None:
    """Side-by-side violin plots: real vs synthetic vs norms."""
    fig, axes = plt.subplots(2, 3, figsize=(14, 8))
    axes = axes.flatten()

    for i, (trait, name) in enumerate(zip(TRAITS, TRAIT_NAMES)):
        ax = axes[i]
        real_vals = [p[trait] for p in real["participants"]]
        synth_vals = [p[trait] for p in synth["participants"]]
        norm_mean = float(TURKISH_NORMS_MEANS[i])

        parts = ax.violinplot(
            [real_vals, synth_vals],
            positions=[0, 1],
            showmeans=True,
            showmedians=True,
            widths=0.7,
        )
        parts["bodies"][0].set_facecolor("#FF7043")
        parts["bodies"][0].set_alpha(0.7)
        parts["bodies"][1].set_facecolor("#42A5F5")
        parts["bodies"][1].set_alpha(0.7)

        ax.axhline(
            norm_mean,
            color="#4CAF50",
            linestyle="--",
            linewidth=1.5,
            label=f"Norm ({norm_mean:.2f})",
        )

        ax.set_xticks([0, 1])
        ax.set_xticklabels(["Real\n(n=26)", "Synthetic\n(n=2000)"])
        ax.set_title(name, fontsize=11, fontweight="bold")
        ax.set_ylim(0, 1)
        ax.legend(fontsize=8, loc="lower right")
        ax.grid(axis="y", alpha=0.3)

    plt.suptitle(
        "Trait Distributions: Real Phase 1 vs Synthetic Personas vs Turkish Norms",
        fontsize=13,
        fontweight="bold",
    )
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    path = OUTPUT_DIR / "fig_real_vs_synthetic_traits.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


# ---------------------------------------------------------------------------
# Figure 2: Archetype distribution comparison
# ---------------------------------------------------------------------------


def fig_archetype_comparison(real: dict, synth: dict) -> None:
    """Grouped bar: archetype distribution real vs synthetic."""
    classifier = PersonaClassifier.default()

    def classify_all(data: dict) -> dict[str, float]:
        counts: dict[str, int] = {}
        for p in data["participants"]:
            persona = PersonaProfile(
                openness=p["O"],
                conscientiousness=p["C"],
                extraversion=p["E"],
                agreeableness=p["A"],
                neuroticism=p["N"],
                sensation_seeking=p["SS"],
            )
            result = classifier.classify(persona)
            name = result.archetype.name
            counts[name] = counts.get(name, 0) + 1
        n = data["n"]
        return {k: v / n for k, v in counts.items()}

    real_dist = classify_all(real)
    synth_dist = classify_all(synth)

    all_archetypes = sorted(set(list(real_dist.keys()) + list(synth_dist.keys())))
    short_names = [a.replace("The ", "") for a in all_archetypes]

    x = np.arange(len(all_archetypes))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 5))

    real_vals = [real_dist.get(a, 0) for a in all_archetypes]
    synth_vals = [synth_dist.get(a, 0) for a in all_archetypes]

    bars1 = ax.bar(
        x - width / 2, real_vals, width, label="Real (n=26)", color="#FF7043", edgecolor="white"
    )
    bars2 = ax.bar(
        x + width / 2,
        synth_vals,
        width,
        label="Synthetic (n=2000)",
        color="#42A5F5",
        edgecolor="white",
    )

    # Annotate percentages
    for bar_group in [bars1, bars2]:
        for bar in bar_group:
            h = bar.get_height()
            if h > 0.01:
                ax.text(
                    bar.get_x() + bar.get_width() / 2, h + 0.01, f"{h:.0%}", ha="center", fontsize=9
                )

    ax.set_xticks(x)
    ax.set_xticklabels(short_names, rotation=15, ha="right")
    ax.set_ylabel("Proportion")
    ax.set_title("Archetype Distribution: Real Phase 1 vs Synthetic")
    ax.legend()
    ax.set_ylim(0, max(max(real_vals), max(synth_vals)) * 1.2)
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    path = OUTPUT_DIR / "fig_real_vs_synthetic_archetypes.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


# ---------------------------------------------------------------------------
# Figure 3: Mode preferences (real survey data)
# ---------------------------------------------------------------------------


def fig_mode_preferences(real: dict) -> None:
    """Bar chart of real mode preferences from Phase 1."""
    modes = ["walk", "shuttle", "bicycle", "scooter"]
    labels = ["Walking", "Shuttle", "Bicycle", "E-Scooter"]
    colors = ["#4CAF50", "#9C27B0", "#2196F3", "#FF9800"]

    means = []
    stds = []
    for mode in modes:
        vals = [p["modes"][mode] for p in real["participants"]]
        means.append(np.mean(vals))
        stds.append(np.std(vals))

    fig, ax = plt.subplots(figsize=(7, 5))
    x = np.arange(len(modes))
    ax.bar(x, means, yerr=stds, capsize=5, color=colors, edgecolor="white", width=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Preference (1-7 Likert)")
    ax.set_title("Transport Mode Preferences (Real Phase 1 Data, n=26)")
    ax.set_ylim(0, 7)
    ax.axhline(4, color="gray", linestyle="--", alpha=0.5, label="Neutral (4)")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    path = OUTPUT_DIR / "fig_real_mode_preferences.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


# ---------------------------------------------------------------------------
# Figure 4: Trait means comparison bar chart
# ---------------------------------------------------------------------------


def fig_trait_means_comparison(real: dict, synth: dict) -> None:
    """Grouped bar: trait means across 3 sources."""
    fig, ax = plt.subplots(figsize=(10, 5))

    real_means = [np.mean([p[t] for p in real["participants"]]) for t in TRAITS]
    synth_means = [np.mean([p[t] for p in synth["participants"]]) for t in TRAITS]
    norm_means = TURKISH_NORMS_MEANS.tolist()

    x = np.arange(len(TRAITS))
    width = 0.25

    ax.bar(
        x - width,
        real_means,
        width,
        label="Real Phase 1 (n=26)",
        color="#FF7043",
        edgecolor="white",
    )
    ax.bar(x, synth_means, width, label="Synthetic (n=2000)", color="#42A5F5", edgecolor="white")
    ax.bar(
        x + width,
        norm_means,
        width,
        label="Turkish Norms (Atak 2013)",
        color="#4CAF50",
        edgecolor="white",
    )

    ax.set_xticks(x)
    ax.set_xticklabels(TRAIT_NAMES, rotation=20, ha="right")
    ax.set_ylabel("Trait Score (0-1)")
    ax.set_title("Mean Trait Scores: Real vs Synthetic vs National Norms")
    ax.legend()
    ax.set_ylim(0, 1.0)
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    path = OUTPUT_DIR / "fig_real_vs_synthetic_means.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved {path}")


# ---------------------------------------------------------------------------
# Statistical comparison
# ---------------------------------------------------------------------------


def print_statistical_comparison(real: dict, synth: dict) -> None:
    """Print trait-by-trait comparison with t-tests."""
    print("\n" + "=" * 70)
    print("REAL vs SYNTHETIC STATISTICAL COMPARISON")
    print("=" * 70)
    print(f"  Real: n={real['n']}  |  Synthetic: n={synth['n']}")
    print(f"{'Trait':<22s} {'Real':>7s} {'Synth':>7s} {'Norm':>7s} {'R-S d':>7s} {'R-N d':>7s}")
    print("-" * 70)

    for i, (trait, name) in enumerate(zip(TRAITS, TRAIT_NAMES)):
        r_vals = np.array([p[trait] for p in real["participants"]])
        s_vals = np.array([p[trait] for p in synth["participants"]])
        norm_m = float(TURKISH_NORMS_MEANS[i])

        # Cohen's d: real vs synthetic
        pooled = np.sqrt((r_vals.std() ** 2 + s_vals.std() ** 2) / 2)
        d_rs = (r_vals.mean() - s_vals.mean()) / pooled if pooled > 0 else 0

        # Cohen's d: real vs norm
        norm_s = float(TURKISH_NORMS_STDS[i])
        pooled_n = np.sqrt((r_vals.std() ** 2 + norm_s**2) / 2)
        d_rn = (r_vals.mean() - norm_m) / pooled_n if pooled_n > 0 else 0

        print(
            f"  {name:<22s} {r_vals.mean():7.3f} {s_vals.mean():7.3f} "
            f"{norm_m:7.3f} {d_rs:+7.3f} {d_rn:+7.3f}"
        )

    print("=" * 70)
    print("  R-S d = Cohen's d (Real vs Synthetic)")
    print("  R-N d = Cohen's d (Real vs Turkish Norm)")
    print()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    """Run full comparison analysis."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading data...")
    real = load_real_data(CSV_PATH)
    synth = load_synthetic_data(n=2000, seed=42)
    print(f"  Real: {real['n']} responses")
    print(f"  Synthetic: {synth['n']} personas")

    print("\nGenerating figures...")
    fig_trait_distributions(real, synth)
    fig_archetype_comparison(real, synth)
    fig_mode_preferences(real)
    fig_trait_means_comparison(real, synth)

    print_statistical_comparison(real, synth)


if __name__ == "__main__":
    main()
