"""Congestion model for edge-level crowding dynamics.

Tracks agent counts on edges and adjusts walk times dynamically.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# BPR (Bureau of Public Roads) congestion function parameters
# t_congested = t_free * (1 + alpha * (volume / capacity) ^ beta)
BPR_ALPHA = 0.15
BPR_BETA = 4.0

# Default capacity per edge width (agents per minute)
DEFAULT_CAPACITY = 20  # ~20 agents/min for 2m wide path
NARROW_CAPACITY = 8    # stairs, narrow paths
WIDE_CAPACITY = 40     # main campus roads


# ---------------------------------------------------------------------------
# Edge congestion tracker
# ---------------------------------------------------------------------------

@dataclass
class CongestionTracker:
    """Tracks and computes congestion on graph edges."""

    _volume: dict[tuple[int, int], int] = field(default_factory=dict)
    _capacity: dict[tuple[int, int], int] = field(default_factory=dict)

    def set_capacity(
        self,
        u: int,
        v: int,
        capacity: int,
    ) -> None:
        """Set the capacity for an edge."""
        self._capacity[(u, v)] = capacity

    def add_agent(self, u: int, v: int) -> None:
        """Record an agent traversing edge (u, v)."""
        key = (u, v)
        self._volume[key] = self._volume.get(key, 0) + 1

    def remove_agent(self, u: int, v: int) -> None:
        """Remove an agent from edge (u, v)."""
        key = (u, v)
        if key in self._volume and self._volume[key] > 0:
            self._volume[key] -= 1

    def get_delay_factor(self, u: int, v: int) -> float:
        """Compute BPR congestion delay factor for edge (u, v).

        Returns a multiplier >= 1.0. At zero volume, returns 1.0.
        At capacity, returns ~1.15. Above capacity, grows rapidly.
        """
        key = (u, v)
        volume = self._volume.get(key, 0)
        capacity = self._capacity.get(key, DEFAULT_CAPACITY)

        if volume <= 0 or capacity <= 0:
            return 1.0

        ratio = volume / capacity
        return 1.0 + BPR_ALPHA * (ratio ** BPR_BETA)

    def get_congested_time(
        self,
        u: int,
        v: int,
        free_flow_time: float,
    ) -> float:
        """Compute congested walk time for an edge."""
        return free_flow_time * self.get_delay_factor(u, v)

    def reset_volumes(self) -> None:
        """Reset all volumes to zero (new time step)."""
        self._volume.clear()

    @property
    def total_volume(self) -> int:
        return sum(self._volume.values())

    @property
    def congested_edges(self) -> int:
        """Number of edges above 50% capacity."""
        count = 0
        for key, vol in self._volume.items():
            cap = self._capacity.get(key, DEFAULT_CAPACITY)
            if vol > cap * 0.5:
                count += 1
        return count


def initialize_capacities(
    tracker: CongestionTracker,
    graph: object,
) -> None:
    """Set edge capacities based on highway type and width.

    Args:
        tracker: Congestion tracker to configure.
        graph: NetworkX graph with edge attributes.
    """
    import networkx as nx

    if not isinstance(graph, (nx.MultiDiGraph, nx.DiGraph)):
        return

    for u, v, data in graph.edges(data=True):
        is_steps = data.get("is_steps", False)
        highway = data.get("highway", "")
        width = data.get("width", 0)

        if is_steps:
            cap = NARROW_CAPACITY
        elif highway in ("primary", "secondary", "tertiary"):
            cap = WIDE_CAPACITY
        elif width and float(width) > 3.0:
            cap = WIDE_CAPACITY
        else:
            cap = DEFAULT_CAPACITY

        tracker.set_capacity(u, v, cap)


# ---------------------------------------------------------------------------
# Speed calibration
# ---------------------------------------------------------------------------

# Walking speeds by mode (m/s)
WALK_SPEED_FLAT = 1.25      # Tobler base speed
WALK_SPEED_UPHILL = 0.85    # uphill (>5% grade)
WALK_SPEED_STAIRS = 0.60    # stairs
WALK_SPEED_DOWNHILL = 1.40  # mild downhill
SCOOTER_SPEED = 3.50        # e-scooter average


@dataclass(frozen=True, slots=True)
class SpeedProfile:
    """Agent-specific speed factors based on persona."""

    base_factor: float = 1.0  # multiplier on base speeds

    @classmethod
    def from_persona(cls, persona_vector: np.ndarray) -> SpeedProfile:
        """Derive speed factor from personality.

        High N → slower (more cautious).
        High SS → faster (risk-tolerant).
        High C → moderate (reliable pace).
        """
        n = persona_vector[4]   # neuroticism
        ss = persona_vector[5]  # sensation seeking
        factor = 1.0 + 0.1 * (ss - 0.5) - 0.05 * (n - 0.5)
        return cls(base_factor=max(0.7, min(1.3, factor)))

    def get_speed(self, base_speed: float) -> float:
        """Apply persona factor to base speed."""
        return base_speed * self.base_factor
