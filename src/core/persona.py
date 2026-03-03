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
    "time", "scenic", "elevation", "reliability",
    "carbon", "crowding", "weather", "lighting",
)

TRAIT_NAMES: tuple[str, ...] = (
    "openness", "conscientiousness", "extraversion",
    "agreeableness", "neuroticism", "sensation_seeking",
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
        return np.array([
            self.openness, self.conscientiousness, self.extraversion,
            self.agreeableness, self.neuroticism, self.sensation_seeking,
        ])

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

    w_time: float        # travel time
    w_scenic: float      # scenic preference (inverted in cost)
    w_elevation: float   # elevation gain
    w_reliability: float # reliability (inverted in cost)
    w_carbon: float      # carbon emission
    w_crowding: float    # crowding level
    w_weather: float     # weather exposure
    w_lighting: float    # safety lighting (inverted in cost)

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
        return np.array([
            self.w_time, self.w_scenic, self.w_elevation,
            self.w_reliability, self.w_carbon,
            self.w_crowding, self.w_weather, self.w_lighting,
        ])


# ---------------------------------------------------------------------------
# MNL weight configuration
# ---------------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class WeightConfig:
    """MNL weight config: β₀ intercepts and γ interaction matrix.

    Implements: βₖ = β₀ₖ + Σⱼ γₖⱼ · Ψⱼ
    """

    beta_0: np.ndarray  # shape (NUM_ATTRIBUTES,)
    gamma: np.ndarray   # shape (NUM_ATTRIBUTES, NUM_TRAITS)
    source: str = "literature"

    def __post_init__(self) -> None:
        if self.beta_0.shape != (NUM_ATTRIBUTES,):
            msg = f"beta_0 must have shape ({NUM_ATTRIBUTES},), got {self.beta_0.shape}"
            raise ValueError(msg)
        if self.gamma.shape != (NUM_ATTRIBUTES, NUM_TRAITS):
            msg = (
                f"gamma must have shape ({NUM_ATTRIBUTES}, {NUM_TRAITS}), "
                f"got {self.gamma.shape}"
            )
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

_DEFAULT_GAMMA = np.array([
    # O     C     E     A     N     SS       attribute
    [0.00, 0.10, 0.00, 0.00, 0.35, 0.00],  # time
    [0.30, 0.00, 0.00, 0.00, 0.00, 0.00],  # scenic
    [0.00, 0.00, 0.00, 0.00, 0.20, -0.15], # elevation
    [0.00, 0.35, 0.00, 0.00, 0.00, 0.00],  # reliability
    [0.00, 0.00, 0.00, 0.25, 0.00, 0.00],  # carbon
    [0.00, 0.00, -0.15, 0.00, 0.25, 0.00], # crowding
    [0.00, 0.00, 0.00, 0.00, 0.20, -0.10], # weather
    [0.00, 0.00, 0.00, 0.00, 0.20, 0.00],  # lighting
])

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
# Synthetic persona generation
# ---------------------------------------------------------------------------

def generate_synthetic_personas(
    n: int,
    *,
    rng: np.random.Generator | None = None,
    means: np.ndarray | None = None,
    stds: np.ndarray | None = None,
) -> list[PersonaProfile]:
    """Generate synthetic persona profiles from multivariate normal.

    Args:
        n: Number of personas to generate.
        rng: Random number generator (for reproducibility).
        means: Mean values [O, C, E, A, N, SS]. Defaults to population norms.
        stds: Standard deviations. Defaults to population norms.
    """
    if rng is None:
        rng = np.random.default_rng()

    if means is None:
        means = np.array([0.60, 0.55, 0.50, 0.55, 0.45, 0.50])
    if stds is None:
        stds = np.array([0.15, 0.14, 0.16, 0.13, 0.16, 0.15])

    cov = np.diag(stds**2)
    samples = rng.multivariate_normal(means, cov, size=n)
    samples = np.clip(samples, 0.0, 1.0)

    return [PersonaProfile.from_vector(row) for row in samples]
