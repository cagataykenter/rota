"""K-means persona classifier with 5 canonical archetypes.

Clusters OCEAN + sensation_seeking vectors into persona types and
provides real-time assignment for new survey responses.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Self

import numpy as np
from sklearn.cluster import KMeans

from src.core.persona import PersonaProfile

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

NUM_ARCHETYPES = 5
RANDOM_STATE = 42


# ---------------------------------------------------------------------------
# Archetype definitions
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Archetype:
    """A canonical persona archetype with centroid and description."""

    name: str
    name_tr: str
    description: str
    centroid: np.ndarray  # shape (NUM_TRAITS,)

    def distance(self, persona: PersonaProfile) -> float:
        """Euclidean distance from persona to archetype centroid."""
        return float(np.linalg.norm(persona.vector - self.centroid))


# 5 canonical archetypes derived from literature
# Centroids are in OCEAN+SS order: [O, C, E, A, N, SS]
DEFAULT_ARCHETYPES: tuple[Archetype, ...] = (
    Archetype(
        name="The Efficient Commuter",
        name_tr="Verimli Yolcu",
        description=(
            "High conscientiousness, low openness. Prioritizes fastest, "
            "most reliable routes. Avoids scenic detours."
        ),
        centroid=np.array([0.35, 0.80, 0.45, 0.55, 0.50, 0.30]),
    ),
    Archetype(
        name="The Explorer",
        name_tr="Kaşif",
        description=(
            "High openness and sensation seeking. Prefers scenic, novel "
            "routes even if longer. Enjoys elevation and adventure."
        ),
        centroid=np.array([0.80, 0.40, 0.60, 0.50, 0.35, 0.80]),
    ),
    Archetype(
        name="The Anxious Walker",
        name_tr="Tedbirli Yürüyüşçü",
        description=(
            "High neuroticism, low sensation seeking. Prefers well-lit, "
            "flat, uncrowded, covered routes. Avoids uncertainty."
        ),
        centroid=np.array([0.40, 0.55, 0.30, 0.55, 0.80, 0.20]),
    ),
    Archetype(
        name="The Social Navigator",
        name_tr="Sosyal Gezgin",
        description=(
            "High extraversion and agreeableness. Comfortable with crowds, "
            "prefers popular routes. Environmentally conscious."
        ),
        centroid=np.array([0.55, 0.50, 0.80, 0.75, 0.35, 0.55]),
    ),
    Archetype(
        name="The Eco-Conscious",
        name_tr="Çevreci",
        description=(
            "High agreeableness, moderate openness. Minimizes carbon, "
            "prefers green routes. Willing to walk longer for lower impact."
        ),
        centroid=np.array([0.60, 0.60, 0.50, 0.80, 0.40, 0.40]),
    ),
)


# ---------------------------------------------------------------------------
# Classifier
# ---------------------------------------------------------------------------


@dataclass
class PersonaClassifier:
    """K-means persona classifier using OCEAN + SS vectors."""

    archetypes: tuple[Archetype, ...]
    _kmeans: KMeans | None = None

    @classmethod
    def default(cls) -> Self:
        """Create classifier with default literature-based archetypes."""
        return cls(archetypes=DEFAULT_ARCHETYPES)

    @classmethod
    def fit_from_profiles(
        cls,
        profiles: list[PersonaProfile],
        n_clusters: int = NUM_ARCHETYPES,
    ) -> Self:
        """Fit K-means from a population of persona profiles."""
        vectors = np.array([p.vector for p in profiles])
        kmeans = KMeans(
            n_clusters=n_clusters,
            random_state=RANDOM_STATE,
            n_init=10,
        )
        kmeans.fit(vectors)

        archetypes = _label_clusters(kmeans.cluster_centers_)
        classifier = cls(archetypes=tuple(archetypes), _kmeans=kmeans)
        return classifier

    def classify(self, persona: PersonaProfile) -> ClassificationResult:
        """Assign a persona to its nearest archetype."""
        if self._kmeans is not None:
            label = int(self._kmeans.predict(persona.vector.reshape(1, -1))[0])
            archetype = self.archetypes[label]
            dist = archetype.distance(persona)
        else:
            distances = [a.distance(persona) for a in self.archetypes]
            label = int(np.argmin(distances))
            archetype = self.archetypes[label]
            dist = distances[label]

        return ClassificationResult(
            archetype=archetype,
            cluster_id=label,
            distance=dist,
            confidence=_distance_to_confidence(dist),
        )

    def classify_batch(
        self,
        profiles: list[PersonaProfile],
    ) -> list[ClassificationResult]:
        """Classify multiple personas."""
        return [self.classify(p) for p in profiles]


@dataclass(frozen=True, slots=True)
class ClassificationResult:
    """Result of persona classification."""

    archetype: Archetype
    cluster_id: int
    distance: float  # Euclidean distance to centroid
    confidence: float  # [0, 1] inverse of distance


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _distance_to_confidence(distance: float) -> float:
    """Convert Euclidean distance to confidence score in [0, 1].

    Max possible distance in 6D unit cube is sqrt(6) ≈ 2.449.
    Uses exponential decay: conf = exp(-2 * dist).
    """
    return float(np.exp(-2.0 * distance))


def _label_clusters(centroids: np.ndarray) -> list[Archetype]:
    """Assign archetype labels to K-means centroids based on trait patterns."""
    archetypes: list[Archetype] = []
    used_names: set[str] = set()

    for centroid in centroids:
        best_match = _match_centroid_to_archetype(centroid, used_names)
        used_names.add(best_match.name)
        archetypes.append(
            Archetype(
                name=best_match.name,
                name_tr=best_match.name_tr,
                description=best_match.description,
                centroid=centroid,
            )
        )

    return archetypes


def _match_centroid_to_archetype(
    centroid: np.ndarray,
    used: set[str],
) -> Archetype:
    """Find the closest default archetype for a centroid."""
    best: Archetype | None = None
    best_dist = float("inf")

    for arch in DEFAULT_ARCHETYPES:
        if arch.name in used:
            continue
        dist = float(np.linalg.norm(centroid - arch.centroid))
        if dist < best_dist:
            best_dist = dist
            best = arch

    if best is None:
        # All names used (more clusters than archetypes), reuse closest
        for arch in DEFAULT_ARCHETYPES:
            dist = float(np.linalg.norm(centroid - arch.centroid))
            if dist < best_dist:
                best_dist = dist
                best = arch

    return best  # type: ignore[return-value]
