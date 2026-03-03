"""LLM response cache for simulation group-and-distill optimization.

Caches LLM re-ranking results by (archetype, weather, is_dark) key,
reducing API calls from O(agents) to O(archetypes × contexts).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from src.llm.reranker import RankedRoute, RoutingContext


def _cache_key(archetype_name: str, context: RoutingContext) -> str:
    """Generate cache key from archetype and context."""
    return f"{archetype_name}|{context.weather}|{context.is_dark}"


@dataclass
class ReRankCache:
    """In-memory cache for LLM re-ranking results."""

    _store: dict[str, list[RankedRoute]] = field(default_factory=dict)
    hits: int = 0
    misses: int = 0

    def get(
        self,
        archetype_name: str,
        context: RoutingContext,
    ) -> list[RankedRoute] | None:
        """Look up cached re-ranking result."""
        key = _cache_key(archetype_name, context)
        result = self._store.get(key)
        if result is not None:
            self.hits += 1
        else:
            self.misses += 1
        return result

    def put(
        self,
        archetype_name: str,
        context: RoutingContext,
        ranked: list[RankedRoute],
    ) -> None:
        """Store a re-ranking result."""
        key = _cache_key(archetype_name, context)
        self._store[key] = ranked

    @property
    def size(self) -> int:
        return len(self._store)

    @property
    def hit_rate(self) -> float:
        total = self.hits + self.misses
        return self.hits / total if total > 0 else 0.0

    def clear(self) -> None:
        self._store.clear()
        self.hits = 0
        self.misses = 0
