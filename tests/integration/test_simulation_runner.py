"""Integration test for the simulation runner.

Runs a small-scale simulation to verify the full pipeline:
graph loading → persona generation → Mesa model → CSV output.
"""

from __future__ import annotations

import numpy as np
import pytest

from simulation.models.campus_model import CampusModel
from src.core.graph import load_campus_graph
from src.core.persona import generate_synthetic_personas


@pytest.fixture(scope="module")
def campus_graph():
    """Load the campus graph once for all tests in this module."""
    return load_campus_graph()


class TestSimulationPipeline:
    def test_end_to_end_small_run(self, campus_graph) -> None:
        """Verify a complete simulation run with real graph."""
        personas = generate_synthetic_personas(
            20,
            rng=np.random.default_rng(42),
        )
        model = CampusModel(
            campus_graph,
            personas,
            trips_per_agent=3,
            use_persona_routing=True,
            seed=42,
        )
        model.run_day()
        results = model.get_results_summary()

        assert results["n_agents"] == 20
        assert results["total_trips"] == 60
        assert results["completed_trips"] == 60
        assert results["completion_rate"] == 1.0
        assert results["avg_walk_time_s"] > 0
        assert results["avg_alignment"] > 0

    def test_baseline_vs_persona_produces_different_alignment(
        self,
        campus_graph,
    ) -> None:
        """Persona routing should produce different alignment than baseline."""
        personas = generate_synthetic_personas(
            50,
            rng=np.random.default_rng(42),
        )

        # Baseline
        base = CampusModel(
            campus_graph,
            personas,
            use_persona_routing=False,
            seed=42,
        )
        base.run_day()
        base_align = base.get_results_summary()["avg_alignment"]

        # Persona-aware
        pers = CampusModel(
            campus_graph,
            personas,
            use_persona_routing=True,
            seed=42,
        )
        pers.run_day()
        pers_align = pers.get_results_summary()["avg_alignment"]

        # Persona routing should produce at least slightly different alignment
        assert pers_align != pytest.approx(base_align, abs=1e-6)

    def test_reproducibility_with_seed(self, campus_graph) -> None:
        """Same seed should produce identical results."""
        personas = generate_synthetic_personas(
            10,
            rng=np.random.default_rng(42),
        )

        model1 = CampusModel(
            campus_graph,
            personas,
            seed=123,
        )
        model1.run_day()
        r1 = model1.get_results_summary()

        model2 = CampusModel(
            campus_graph,
            personas,
            seed=123,
        )
        model2.run_day()
        r2 = model2.get_results_summary()

        assert r1["avg_walk_time_s"] == pytest.approx(r2["avg_walk_time_s"])
        assert r1["avg_alignment"] == pytest.approx(r2["avg_alignment"])
