"""Infrastructure optimization for multi-modal campus mobility.

Solves facility location problems (p-median) for bike stations,
scooter docks, shuttle stops, and parking lots. Compares current
infrastructure placement against demand-optimized alternatives.
"""

from __future__ import annotations

from dataclasses import dataclass

import networkx as nx
import numpy as np

from src.agents.demand import CAMPUS_ZONES, snap_zone_to_node
from src.core.multimodal_graph import _haversine_m


@dataclass(frozen=True, slots=True)
class FacilityPlacement:
    """A proposed or existing facility location."""

    name: str
    lat: float
    lon: float
    node_id: int
    capacity: int
    demand_score: float = 0.0


@dataclass(frozen=True, slots=True)
class OptimizationResult:
    """Comparison of current vs optimized infrastructure."""

    mode: str
    current: list[FacilityPlacement]
    optimized: list[FacilityPlacement]
    current_coverage: float
    optimized_coverage: float
    improvement_pct: float


class InfrastructureOptimizer:
    """Optimize placement of multi-modal infrastructure.

    Uses demand patterns from campus zones and agent simulation
    to find optimal facility locations via p-median heuristic.
    """

    def __init__(
        self,
        graph: nx.MultiDiGraph,
        demand_weights: np.ndarray | None = None,
    ) -> None:
        self.graph = graph
        self.zones = CAMPUS_ZONES
        self._zone_nodes = [snap_zone_to_node(z, graph) for z in self.zones]

        if demand_weights is None:
            demand_weights = np.array([z.capacity for z in self.zones], dtype=float)
        self.demand_weights = demand_weights / demand_weights.sum()

    def optimize_facilities(
        self,
        existing: list[dict],
        n_facilities: int,
        mode: str,
        candidate_nodes: list[int] | None = None,
    ) -> OptimizationResult:
        """Optimize facility placement for a given mode.

        Args:
            existing: Current facility dicts with lat, lon, capacity.
            n_facilities: Number of facilities to place.
            mode: Transport mode name.
            candidate_nodes: Nodes to consider (all zone nodes if None).
        """
        if candidate_nodes is None:
            candidate_nodes = self._zone_nodes

        # Score current placement
        current_placements = self._score_existing(existing)
        current_cov = self._compute_coverage(current_placements)

        # P-median optimization
        optimized = self._p_median_greedy(
            candidate_nodes,
            n_facilities,
        )
        optimized_cov = self._compute_coverage(optimized)

        improvement = (optimized_cov - current_cov) / max(current_cov, 1e-6) * 100

        return OptimizationResult(
            mode=mode,
            current=current_placements,
            optimized=optimized,
            current_coverage=current_cov,
            optimized_coverage=optimized_cov,
            improvement_pct=improvement,
        )

    def optimize_bike_stations(
        self,
        existing: list[dict],
        n_stations: int = 8,
    ) -> OptimizationResult:
        """Optimize bike station placement."""
        return self.optimize_facilities(existing, n_stations, "bicycle")

    def optimize_scooter_docks(
        self,
        existing: list[dict],
        n_docks: int = 8,
    ) -> OptimizationResult:
        """Optimize scooter dock placement."""
        return self.optimize_facilities(existing, n_docks, "scooter")

    def optimize_parking(
        self,
        existing: list[dict],
        n_lots: int = 4,
    ) -> OptimizationResult:
        """Optimize parking lot placement."""
        # Parking has entrance-biased demand
        entrance_weights = np.array([5.0 if z.zone_type == "entrance" else 1.0 for z in self.zones])
        entrance_weights /= entrance_weights.sum()

        old_weights = self.demand_weights
        self.demand_weights = entrance_weights
        result = self.optimize_facilities(existing, n_lots, "car")
        self.demand_weights = old_weights
        return result

    def evaluate_shuttle_coverage(
        self,
        routes: list[dict],
    ) -> dict:
        """Assess shuttle route coverage of demand zones."""
        covered_zones = set()
        for route in routes:
            for stop in route.get("stops", []):
                for i, zone in enumerate(self.zones):
                    dist = _haversine_m(
                        stop["lat"],
                        stop["lon"],
                        zone.lat,
                        zone.lon,
                    )
                    if dist < 200:  # within 200m of a stop
                        covered_zones.add(i)

        coverage = sum(self.demand_weights[i] for i in covered_zones)
        uncovered = [self.zones[i].name for i in range(len(self.zones)) if i not in covered_zones]

        return {
            "coverage_pct": float(coverage * 100),
            "covered_zones": len(covered_zones),
            "total_zones": len(self.zones),
            "uncovered_zones": uncovered,
        }

    def compare_scenarios(
        self,
        current_infra: dict,
        optimized_results: dict[str, OptimizationResult],
    ) -> dict:
        """Compare current vs optimized across all modes."""
        summary = {}
        for mode, result in optimized_results.items():
            summary[mode] = {
                "current_coverage": result.current_coverage,
                "optimized_coverage": result.optimized_coverage,
                "improvement_pct": result.improvement_pct,
                "current_count": len(result.current),
                "optimized_count": len(result.optimized),
            }
        return summary

    # -----------------------------------------------------------------
    # P-median greedy heuristic
    # -----------------------------------------------------------------

    def _p_median_greedy(
        self,
        candidates: list[int],
        p: int,
    ) -> list[FacilityPlacement]:
        """Greedy p-median: pick facilities maximizing demand coverage."""
        selected: list[int] = []
        remaining = set(candidates)

        for _ in range(min(p, len(candidates))):
            best_node = None
            best_score = -1.0

            for node in remaining:
                score = self._marginal_coverage(node, selected)
                if score > best_score:
                    best_score = score
                    best_node = node

            if best_node is not None:
                selected.append(best_node)
                remaining.discard(best_node)

        return self._nodes_to_placements(selected)

    def _marginal_coverage(
        self,
        node: int,
        already_selected: list[int],
    ) -> float:
        """Compute marginal coverage gain from adding a facility."""
        node_data = self.graph.nodes[node]
        node_lat = float(node_data.get("y", 0))
        node_lon = float(node_data.get("x", 0))

        score = 0.0
        for i, zone in enumerate(self.zones):
            dist = _haversine_m(node_lat, node_lon, zone.lat, zone.lon)
            # Coverage decays with distance (300m effective radius)
            zone_cov = max(0, 1.0 - dist / 300.0)

            # Check if already covered by existing facilities
            existing_cov = 0.0
            for sel in already_selected:
                sel_data = self.graph.nodes[sel]
                sel_dist = _haversine_m(
                    float(sel_data.get("y", 0)),
                    float(sel_data.get("x", 0)),
                    zone.lat,
                    zone.lon,
                )
                existing_cov = max(existing_cov, max(0, 1.0 - sel_dist / 300.0))

            # Marginal gain
            gain = max(0, zone_cov - existing_cov)
            score += gain * self.demand_weights[i]

        return score

    def _compute_coverage(
        self,
        placements: list[FacilityPlacement],
    ) -> float:
        """Compute total weighted coverage of demand zones."""
        total = 0.0
        for i, zone in enumerate(self.zones):
            best_cov = 0.0
            for p in placements:
                dist = _haversine_m(p.lat, p.lon, zone.lat, zone.lon)
                cov = max(0, 1.0 - dist / 300.0)
                best_cov = max(best_cov, cov)
            total += best_cov * self.demand_weights[i]
        return total

    def _score_existing(
        self,
        facilities: list[dict],
    ) -> list[FacilityPlacement]:
        """Convert existing facility dicts to scored FacilityPlacements."""
        placements = []
        for f in facilities:
            from src.agents.demand import CampusZone

            zone = CampusZone(
                name=f["name"],
                lat=f["lat"],
                lon=f["lon"],
                zone_type="infra",
                capacity=f.get("capacity", 0),
            )
            node_id = snap_zone_to_node(zone, self.graph)

            # Demand score = sum of nearby zone weights
            demand = 0.0
            for i, z in enumerate(self.zones):
                dist = _haversine_m(f["lat"], f["lon"], z.lat, z.lon)
                if dist < 300:
                    demand += self.demand_weights[i]

            placements.append(
                FacilityPlacement(
                    name=f["name"],
                    lat=f["lat"],
                    lon=f["lon"],
                    node_id=node_id,
                    capacity=f.get("capacity", 0),
                    demand_score=demand,
                )
            )
        return placements

    def _nodes_to_placements(
        self,
        nodes: list[int],
    ) -> list[FacilityPlacement]:
        """Convert graph nodes to FacilityPlacements."""
        placements = []
        for i, node in enumerate(nodes):
            data = self.graph.nodes[node]
            lat = float(data.get("y", 0))
            lon = float(data.get("x", 0))

            demand = 0.0
            for j, zone in enumerate(self.zones):
                dist = _haversine_m(lat, lon, zone.lat, zone.lon)
                if dist < 300:
                    demand += self.demand_weights[j]

            placements.append(
                FacilityPlacement(
                    name=f"Optimized-{i + 1}",
                    lat=lat,
                    lon=lon,
                    node_id=node,
                    capacity=20,
                    demand_score=demand,
                )
            )
        return placements
