"""Generate the README hero figure for rota.

Run: uv run python scripts/make_hero.py  ->  assets/hero.png
Visualizes the MNL interaction matrix (personality -> route-attribute weight)
and how two contrasting personas get different route-cost priorities.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src.core.persona import (
    ATTRIBUTE_NAMES,
    DEFAULT_CONFIG,
    TRAIT_NAMES,
    PersonaProfile,
    derive_weights,
)


def _weights(vec: list[float]) -> np.ndarray:
    p = PersonaProfile.from_vector(np.array(vec, dtype=float))
    w = derive_weights(p)
    return np.asarray(w.as_array(), dtype=float)


def main() -> None:
    gamma = np.asarray(DEFAULT_CONFIG.gamma, dtype=float)  # (8 attrs, 6 traits)
    attrs = [a.replace("_", " ") for a in ATTRIBUTE_NAMES]
    traits = list(TRAIT_NAMES)

    plt.rcParams.update({"figure.facecolor": "white", "font.size": 10})
    fig, (axh, axb) = plt.subplots(1, 2, figsize=(13, 5.4), gridspec_kw={"width_ratios": [1.15, 1]})
    fig.suptitle(
        "rota — personality drives route preference (MNL discrete choice)",
        fontsize=13,
        fontweight="bold",
    )

    # Left: the gamma interaction matrix as a heatmap
    vmax = np.abs(gamma).max()
    im = axh.imshow(gamma, cmap="RdBu_r", vmin=-vmax, vmax=vmax, aspect="auto")
    axh.set_xticks(range(len(traits)), traits)
    axh.set_yticks(range(len(attrs)), attrs)
    axh.set_title("γ interaction matrix  (trait × route attribute)", fontweight="bold")
    for i in range(gamma.shape[0]):
        for j in range(gamma.shape[1]):
            v = gamma[i, j]
            if abs(v) > 1e-9:
                axh.text(
                    j,
                    i,
                    f"{v:+.2f}",
                    ha="center",
                    va="center",
                    fontsize=8,
                    color="white" if abs(v) > 0.6 * vmax else "black",
                )
    fig.colorbar(im, ax=axh, fraction=0.046, pad=0.04, label="weight shift")

    # Right: two contrasting personas -> different cost weights
    #                     O    C    E    A    N    SS
    anxious = _weights([0.30, 0.55, 0.25, 0.55, 0.95, 0.10])
    adventurer = _weights([0.90, 0.30, 0.80, 0.40, 0.10, 0.95])
    x = np.arange(len(attrs))
    axb.barh(x - 0.2, anxious, height=0.4, color="#2563eb", label="Anxious Walker (high N)")
    axb.barh(x + 0.2, adventurer, height=0.4, color="#f59e0b", label="Adventurer (high SS)")
    axb.set_yticks(x, attrs)
    axb.invert_yaxis()
    axb.set_xlabel("normalized route-cost weight  (Σ = 1)")
    axb.set_title("same trip, different priorities", fontweight="bold")
    axb.legend(fontsize=9, framealpha=0.6)
    axb.grid(axis="x", alpha=0.25)
    for s in ("top", "right"):
        axb.spines[s].set_visible(False)

    fig.tight_layout(rect=(0, 0, 1, 0.95))
    out = Path(__file__).resolve().parents[1] / "assets" / "hero.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=140, bbox_inches="tight")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
