"""Psychometric persona model and MNL weight derivation.

Maps Big Five (OCEAN) + Sensation Seeking personality scores to mobility
routing weights using the MNL formulation: βₖ = β₀ₖ + Σⱼ γₖⱼ · Ψⱼ.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Self

import numpy as np

# ---------------------------------------------------------------------------
# Dimensions
# ---------------------------------------------------------------------------

NUM_ATTRIBUTES = 8
NUM_TRAITS = 6

ATTRIBUTE_NAMES: tuple[str, ...] = (
    "time",
    "scenic",
    "elevation",
    "reliability",
    "carbon",
    "crowding",
    "weather",
    "lighting",
)

TRAIT_NAMES: tuple[str, ...] = (
    "openness",
    "conscientiousness",
    "extraversion",
    "agreeableness",
    "neuroticism",
    "sensation_seeking",
)


# ---------------------------------------------------------------------------
# Persona profile
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class PersonaProfile:
    """Big Five + Sensation Seeking personality profile, normalized to [0, 1]."""

    openness: float
    conscientiousness: float
    extraversion: float
    agreeableness: float
    neuroticism: float
    sensation_seeking: float

    def __post_init__(self) -> None:
        for name in TRAIT_NAMES:
            value = getattr(self, name)
            if not 0.0 <= value <= 1.0:
                msg = f"{name} must be in [0, 1], got {value}"
                raise ValueError(msg)

    @property
    def vector(self) -> np.ndarray:
        """Return traits as numpy array [O, C, E, A, N, SS]."""
        return np.array(
            [
                self.openness,
                self.conscientiousness,
                self.extraversion,
                self.agreeableness,
                self.neuroticism,
                self.sensation_seeking,
            ]
        )

    @classmethod
    def from_vector(cls, v: np.ndarray | list[float]) -> Self:
        """Create from [O, C, E, A, N, SS] vector."""
        arr = np.asarray(v)
        if arr.shape != (NUM_TRAITS,):
            msg = f"Expected {NUM_TRAITS}-element vector, got shape {arr.shape}"
            raise ValueError(msg)
        return cls(
            openness=float(arr[0]),
            conscientiousness=float(arr[1]),
            extraversion=float(arr[2]),
            agreeableness=float(arr[3]),
            neuroticism=float(arr[4]),
            sensation_seeking=float(arr[5]),
        )

    def cosine_similarity(self, other: PersonaProfile) -> float:
        """Cosine similarity between two persona profiles."""
        a, b = self.vector, other.vector
        dot = np.dot(a, b)
        norm = np.linalg.norm(a) * np.linalg.norm(b)
        if norm == 0:
            return 0.0
        return float(dot / norm)


# ---------------------------------------------------------------------------
# Mobility weights
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class MobilityWeights:
    """Persona-derived weights for the route cost function.

    All weights are non-negative and sum to 1.0.
    """

    w_time: float  # travel time
    w_scenic: float  # scenic preference (inverted in cost)
    w_elevation: float  # elevation gain
    w_reliability: float  # reliability (inverted in cost)
    w_carbon: float  # carbon emission
    w_crowding: float  # crowding level
    w_weather: float  # weather exposure
    w_lighting: float  # safety lighting (inverted in cost)

    def __post_init__(self) -> None:
        weights = self.as_array()
        if np.any(weights < 0):
            msg = "All weights must be non-negative"
            raise ValueError(msg)
        total = weights.sum()
        if not np.isclose(total, 1.0, atol=1e-6):
            msg = f"Weights must sum to 1.0, got {total}"
            raise ValueError(msg)

    def as_array(self) -> np.ndarray:
        """Return weights as numpy array matching ATTRIBUTE_NAMES order."""
        return np.array(
            [
                self.w_time,
                self.w_scenic,
                self.w_elevation,
                self.w_reliability,
                self.w_carbon,
                self.w_crowding,
                self.w_weather,
                self.w_lighting,
            ]
        )


# ---------------------------------------------------------------------------
# MNL weight configuration
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class WeightConfig:
    """MNL weight config: β₀ intercepts and γ interaction matrix.

    Implements: βₖ = β₀ₖ + Σⱼ γₖⱼ · Ψⱼ
    """

    beta_0: np.ndarray  # shape (NUM_ATTRIBUTES,)
    gamma: np.ndarray  # shape (NUM_ATTRIBUTES, NUM_TRAITS)
    source: str = "literature"

    def __post_init__(self) -> None:
        if self.beta_0.shape != (NUM_ATTRIBUTES,):
            msg = f"beta_0 must have shape ({NUM_ATTRIBUTES},), got {self.beta_0.shape}"
            raise ValueError(msg)
        if self.gamma.shape != (NUM_ATTRIBUTES, NUM_TRAITS):
            msg = f"gamma must have shape ({NUM_ATTRIBUTES}, {NUM_TRAITS}), got {self.gamma.shape}"
            raise ValueError(msg)

    @classmethod
    def from_json(cls, path: str | Path) -> Self:
        """Load weight configuration from a JSON file."""
        data = json.loads(Path(path).read_text())
        return cls(
            beta_0=np.array(data["beta_0"]),
            gamma=np.array(data["gamma"]),
            source=data.get("source", "biogeme"),
        )

    def to_json(self, path: str | Path) -> None:
        """Save weight configuration to JSON."""
        data = {
            "source": self.source,
            "attribute_names": list(ATTRIBUTE_NAMES),
            "trait_names": list(TRAIT_NAMES),
            "beta_0": self.beta_0.tolist(),
            "gamma": self.gamma.tolist(),
        }
        Path(path).write_text(json.dumps(data, indent=2))


# ---------------------------------------------------------------------------
# Default (Phase 1) literature-based coefficients
# ---------------------------------------------------------------------------

# Rows: [time, scenic, elevation, reliability, carbon, crowding, weather, lighting]
# Cols: [O, C, E, A, N, SS]
_DEFAULT_BETA_0 = np.array([0.25, 0.08, 0.10, 0.08, 0.05, 0.08, 0.05, 0.05])

_DEFAULT_GAMMA = np.array(
    [
        # O     C     E     A     N     SS       attribute
        [0.00, 0.10, 0.00, 0.00, 0.35, 0.00],  # time
        [0.30, 0.00, 0.00, 0.00, 0.00, 0.00],  # scenic
        [0.00, 0.00, 0.00, 0.00, 0.20, -0.15],  # elevation
        [0.00, 0.35, 0.00, 0.00, 0.00, 0.00],  # reliability
        [0.00, 0.00, 0.00, 0.25, 0.00, 0.00],  # carbon
        [0.00, 0.00, -0.15, 0.00, 0.25, 0.00],  # crowding
        [0.00, 0.00, 0.00, 0.00, 0.20, -0.10],  # weather
        [0.00, 0.00, 0.00, 0.00, 0.20, 0.00],  # lighting
    ]
)

DEFAULT_CONFIG = WeightConfig(
    beta_0=_DEFAULT_BETA_0,
    gamma=_DEFAULT_GAMMA,
    source="literature",
)


# ---------------------------------------------------------------------------
# Weight derivation
# ---------------------------------------------------------------------------


def derive_weights(
    persona: PersonaProfile,
    *,
    config: WeightConfig | None = None,
) -> MobilityWeights:
    """Derive mobility routing weights from a persona using MNL formulation.

    Implements: βₖ = β₀ₖ + Σⱼ γₖⱼ · Ψⱼ
    Weights are floored at 1e-4 (prevents negatives) and normalized to sum=1.

    Args:
        persona: Personality profile with OCEAN + sensation seeking.
        config: MNL coefficient config. Defaults to literature-based.
    """
    if config is None:
        config = DEFAULT_CONFIG

    psi = persona.vector
    raw = config.beta_0 + config.gamma @ psi
    raw = np.maximum(raw, 1e-4)
    normalized = raw / raw.sum()

    return MobilityWeights(
        w_time=float(normalized[0]),
        w_scenic=float(normalized[1]),
        w_elevation=float(normalized[2]),
        w_reliability=float(normalized[3]),
        w_carbon=float(normalized[4]),
        w_crowding=float(normalized[5]),
        w_weather=float(normalized[6]),
        w_lighting=float(normalized[7]),
    )


# ---------------------------------------------------------------------------
# Population norms
# ---------------------------------------------------------------------------

# Western norms (original defaults, kept for backward compatibility)
WESTERN_NORMS_MEANS = np.array([0.60, 0.55, 0.50, 0.55, 0.45, 0.50])
WESTERN_NORMS_STDS = np.array([0.15, 0.14, 0.16, 0.13, 0.16, 0.15])

# Turkish university norms (Atak, 2013, N=926, normalized to [0,1])
TURKISH_NORMS_MEANS = np.array([0.62, 0.57, 0.48, 0.56, 0.43, 0.48])
TURKISH_NORMS_STDS = np.array([0.14, 0.13, 0.15, 0.12, 0.15, 0.14])

# Big Five trait correlation matrix [O, C, E, A, N, SS]
# Sources: van der Linden et al. (2010), Zuckerman (1994)
# N↔E: -0.35, A↔C: 0.25, O↔SS: 0.30, O↔E: 0.20, N↔A: -0.25
_TRAIT_CORRELATIONS = np.array(
    [
        # O     C     E     A     N     SS
        [1.00, 0.05, 0.20, 0.10, -0.15, 0.30],  # O
        [0.05, 1.00, 0.10, 0.25, -0.25, -0.10],  # C
        [0.20, 0.10, 1.00, 0.15, -0.35, 0.20],  # E
        [0.10, 0.25, 0.15, 1.00, -0.25, -0.05],  # A
        [-0.15, -0.25, -0.35, -0.25, 1.00, -0.15],  # N
        [0.30, -0.10, 0.20, -0.05, -0.15, 1.00],  # SS
    ]
)


def _build_covariance(
    stds: np.ndarray,
    correlations: np.ndarray | None = None,
) -> np.ndarray:
    """Build covariance matrix from stds and optional correlation matrix."""
    if correlations is None:
        return np.diag(stds**2)
    cov = np.outer(stds, stds) * correlations
    # Ensure positive semi-definite via eigenvalue clipping
    eigvals, eigvecs = np.linalg.eigh(cov)
    eigvals = np.maximum(eigvals, 1e-8)
    return eigvecs @ np.diag(eigvals) @ eigvecs.T


# ---------------------------------------------------------------------------
# Synthetic persona generation
# ---------------------------------------------------------------------------


def generate_synthetic_personas(
    n: int,
    *,
    rng: np.random.Generator | None = None,
    means: np.ndarray | None = None,
    stds: np.ndarray | None = None,
    correlations: np.ndarray | None = None,
    norms: str = "western",
) -> list[PersonaProfile]:
    """Generate synthetic persona profiles from multivariate normal.

    Args:
        n: Number of personas to generate.
        rng: Random number generator (for reproducibility).
        means: Mean values [O, C, E, A, N, SS]. Overrides norms.
        stds: Standard deviations. Overrides norms.
        correlations: Trait correlation matrix (6x6). None = independent.
        norms: Population norms preset: "western", "turkish", or "custom".
            "turkish" uses Atak 2013 norms with trait correlations.
            "western" uses original defaults with independent traits.
            "custom" requires explicit means/stds.
    """
    if rng is None:
        rng = np.random.default_rng()

    if means is None or stds is None:
        if norms == "turkish":
            means = means if means is not None else TURKISH_NORMS_MEANS
            stds = stds if stds is not None else TURKISH_NORMS_STDS
            if correlations is None:
                correlations = _TRAIT_CORRELATIONS
        else:
            means = means if means is not None else WESTERN_NORMS_MEANS
            stds = stds if stds is not None else WESTERN_NORMS_STDS

    cov = _build_covariance(stds, correlations)
    samples = rng.multivariate_normal(means, cov, size=n)
    samples = np.clip(samples, 0.0, 1.0)

    return [PersonaProfile.from_vector(row) for row in samples]


def bootstrap_personas_from_field(
    n: int,
    field_data_path: str | Path = "data/field_study/participants.csv",
    *,
    rng: np.random.Generator | None = None,
    noise_sigma: float = 0.02,
) -> list[PersonaProfile]:
    """Bootstrap synthetic personas from real field study data.

    Resamples with replacement from the 80 real participant profiles
    and adds small Gaussian noise to avoid exact duplicates.

    Args:
        n: Number of personas to generate.
        field_data_path: Path to participants CSV (must have o,c,e,a,n,ss cols).
        rng: Random number generator.
        noise_sigma: Std of Gaussian noise added to resampled profiles.
    """
    import pandas as pd

    if rng is None:
        rng = np.random.default_rng()

    df = pd.read_csv(field_data_path)
    trait_cols = ["o", "c", "e", "a", "n", "ss"]
    traits = df[trait_cols].values  # (N_real, 6)

    indices = rng.integers(0, len(traits), size=n)
    samples = traits[indices].copy()

    if noise_sigma > 0:
        noise = rng.normal(0, noise_sigma, size=samples.shape)
        samples = np.clip(samples + noise, 0.0, 1.0)

    return [PersonaProfile.from_vector(row) for row in samples]


# ---------------------------------------------------------------------------
# Multi-modal mode choice: delta matrix (δ)
# ---------------------------------------------------------------------------

MODE_NAMES: tuple[str, ...] = (
    "walk",
    "bicycle",
    "scooter",
    "shuttle",
    "car",
)

# δ[mode][trait] — personality × mode interaction coefficients
# Positive = personality trait increases preference for this mode
# Derived from literature hypotheses:
#   - High N → walk (safe, predictable) and car (control)
#   - High O, SS → bicycle, scooter (novel, adventurous)
#   - High C → shuttle (reliable, scheduled)
#   - High A → eco modes (bicycle, walk)
#   - High E → social modes (shuttle, shared scooter)
_DEFAULT_DELTA = np.array(
    [
        #   O      C      E      A      N      SS
        [+0.10, +0.05, -0.05, +0.05, +0.10, -0.05],  # walk
        [+0.15, -0.05, +0.10, +0.00, -0.15, +0.20],  # bicycle
        [+0.10, -0.10, +0.05, -0.05, -0.10, +0.25],  # scooter
        [-0.05, +0.15, -0.10, +0.10, +0.05, -0.10],  # shuttle
        [-0.10, +0.10, -0.05, -0.05, +0.15, -0.15],  # car
    ]
)

# Baseline mode preference (before personality interaction)
_DEFAULT_MODE_BASELINE = np.array([0.35, 0.15, 0.10, 0.25, 0.15])


def derive_multimodal_weights(
    persona: PersonaProfile,
    *,
    config: WeightConfig | None = None,
    delta: np.ndarray | None = None,
    mode_baseline: np.ndarray | None = None,
) -> tuple[MobilityWeights, dict[str, float]]:
    """Derive route weights AND mode preferences from personality.

    Returns:
        (route_weights, mode_preferences) where mode_preferences is a
        dict like {"walk": 0.35, "bicycle": 0.20, ...} summing to 1.0.
    """
    route_weights = derive_weights(persona, config=config)

    if delta is None:
        delta = _DEFAULT_DELTA
    if mode_baseline is None:
        mode_baseline = _DEFAULT_MODE_BASELINE

    psi = persona.vector
    raw_prefs = mode_baseline + delta @ psi

    # Floor at small positive value and normalize
    raw_prefs = np.maximum(raw_prefs, 1e-4)
    normalized = raw_prefs / raw_prefs.sum()

    mode_prefs = {name: float(normalized[i]) for i, name in enumerate(MODE_NAMES)}

    return route_weights, mode_prefs
