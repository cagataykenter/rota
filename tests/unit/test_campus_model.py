"""Unit tests for Mesa campus simulation model."""

from __future__ import annotations

import networkx as nx
import numpy as np

from simulation.models.campus_model import CampusModel
from src.core.persona import generate_synthetic_personas


def _make_simple_graph() -> nx.MultiDiGraph:
    """Create a small connected graph for model testing."""
    G = nx.MultiDiGraph()
    # Nodes near campus zone locations
    coords = [
        (29.050, 41.084),
        (29.049, 41.084),
        (29.044, 41.087),
        (29.045, 41.087),
        (29.051, 41.089),
        (29.042, 41.086),
        (29.043, 41.088),
        (29.047, 41.085),
        (29.051, 41.083),
        (29.050, 41.079),
        (29.042, 41.090),
    ]
    for i, (x, y) in enumerate(coords):
        G.add_node(i, x=x, y=y, elevation=10.0)

    # Fully connect with edges
    for i in range(len(coords)):
        for j in range(len(coords)):
            if i != j:
                G.add_edge(
                    i,
                    j,
                    key=0,
                    length=200.0,
                    walk_time_s=160.0,
                    grade=0.05,
                    highway="footway",
                    scenic_score=0.5,
                    crowding_level=0.3,
                    weather_exposure=0.9,
                    safety_lighting=0.5,
                )
    G.graph["crs"] = "EPSG:4326"
    return G


class TestCampusModel:
    def test_model_creates_agents(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(10, rng=np.random.default_rng(42))
        model = CampusModel(G, personas, seed=42)
        assert len(list(model.agents)) == 10

    def test_model_runs_without_error(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(20, rng=np.random.default_rng(42))
        model = CampusModel(G, personas, seed=42)
        # Run 60 steps (1 hour of simulated time)
        for _ in range(60):
            model.step()

    def test_agents_complete_trips(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(10, rng=np.random.default_rng(42))
        model = CampusModel(G, personas, seed=42)
        model.run_day()
        results = model.get_results_summary()
        assert results["completed_trips"] > 0
        assert results["completion_rate"] > 0

    def test_persona_routing_produces_alignment(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(10, rng=np.random.default_rng(42))
        model = CampusModel(G, personas, use_persona_routing=True, seed=42)
        model.run_day()
        results = model.get_results_summary()
        if results["completed_trips"] > 0:
            assert results["avg_alignment"] > 0

    def test_utilitarian_mode(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(10, rng=np.random.default_rng(42))
        model = CampusModel(G, personas, use_persona_routing=False, seed=42)
        model.run_day()
        results = model.get_results_summary()
        assert results["completed_trips"] > 0

    def test_data_collector_works(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(10, rng=np.random.default_rng(42))
        model = CampusModel(G, personas, seed=42)
        for _ in range(10):
            model.step()
        model_data = model.datacollector.get_model_vars_dataframe()
        assert len(model_data) == 10  # 10 steps collected

    def test_results_summary_fields(self) -> None:
        G = _make_simple_graph()
        personas = generate_synthetic_personas(5, rng=np.random.default_rng(42))
        model = CampusModel(G, personas, seed=42)
        model.run_day()
        results = model.get_results_summary()
        assert "n_agents" in results
        assert "completed_trips" in results
        assert "avg_walk_time_s" in results
        assert "avg_alignment" in results
        assert results["n_agents"] == 5
