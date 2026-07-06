"""Tests for experiment framework."""

from __future__ import annotations

from pathlib import Path

import pytest

from simulation.experiments.framework import (
    ExperimentCondition,
    ExperimentConfig,
    ExperimentRunner,
    RunResult,
    compare_conditions,
)

# ---------------------------------------------------------------------------
# Config loading
# ---------------------------------------------------------------------------


class TestExperimentConfig:
    def test_load_from_yaml(self, tmp_path: Path) -> None:
        yaml_content = """
name: test_experiment
description: A test experiment
n_runs: 5
conditions:
  - name: baseline
    routing_mode: baseline
    n_agents: 100
    trips_per_agent: 2
    use_llm: false
  - name: persona
    routing_mode: persona
    n_agents: 100
    trips_per_agent: 2
    use_llm: false
"""
        config_path = tmp_path / "test.yaml"
        config_path.write_text(yaml_content)

        config = ExperimentConfig.from_yaml(config_path)
        assert config.name == "test_experiment"
        assert config.n_runs == 5
        assert len(config.conditions) == 2
        assert config.conditions[0].name == "baseline"
        assert config.conditions[1].routing_mode == "persona"

    def test_round_trip_yaml(self, tmp_path: Path) -> None:
        config = ExperimentConfig(
            name="round_trip",
            description="Test round trip",
            n_runs=10,
            conditions=[
                ExperimentCondition(name="a", routing_mode="baseline"),
                ExperimentCondition(name="b", routing_mode="persona"),
            ],
        )
        path = tmp_path / "config.yaml"
        config.to_yaml(path)

        loaded = ExperimentConfig.from_yaml(path)
        assert loaded.name == config.name
        assert loaded.n_runs == config.n_runs
        assert len(loaded.conditions) == 2

    def test_default_values(self) -> None:
        cond = ExperimentCondition(name="test", routing_mode="baseline")
        assert cond.n_agents == 2000
        assert cond.trips_per_agent == 3
        assert cond.use_llm is False
        assert cond.top_k == 5


# ---------------------------------------------------------------------------
# Run result and CSV saving
# ---------------------------------------------------------------------------


class TestRunResult:
    def test_save_results(self, tmp_path: Path) -> None:
        config = ExperimentConfig(name="test", description="", n_runs=1)
        runner = ExperimentRunner(config=config)
        runner.results = [
            RunResult(
                condition="baseline",
                run_id=0,
                seed=42,
                avg_walk_time_s=2000.0,
                std_walk_time_s=100.0,
                avg_alignment=0.72,
                std_alignment=0.01,
                completed_trips=6000,
                total_trips=6000,
                elapsed_s=50.0,
            ),
        ]

        path = runner.save_results(tmp_path / "results.csv")
        assert path.exists()

        import csv

        with open(path) as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        assert len(rows) == 1
        assert rows[0]["condition"] == "baseline"
        assert float(rows[0]["avg_alignment"]) == pytest.approx(0.72)


# ---------------------------------------------------------------------------
# Statistical comparison
# ---------------------------------------------------------------------------


class TestCompareConditions:
    def test_significant_difference(self) -> None:
        results = []
        for i in range(30):
            results.append(
                RunResult(
                    condition="baseline",
                    run_id=i,
                    seed=i,
                    avg_walk_time_s=2000,
                    std_walk_time_s=100,
                    avg_alignment=0.72 + 0.001 * (i % 3 - 1),
                    std_alignment=0.01,
                    completed_trips=6000,
                    total_trips=6000,
                    elapsed_s=50,
                )
            )
            results.append(
                RunResult(
                    condition="persona",
                    run_id=i,
                    seed=i,
                    avg_walk_time_s=2020,
                    std_walk_time_s=100,
                    avg_alignment=0.75 + 0.001 * (i % 3 - 1),
                    std_alignment=0.01,
                    completed_trips=6000,
                    total_trips=6000,
                    elapsed_s=55,
                )
            )

        stats = compare_conditions(results, "baseline", "persona")
        assert stats["significant"] == True  # noqa: E712
        assert stats["p_value"] < 0.05
        assert stats["cohens_d"] > 0
        assert stats["n_a"] == 30
        assert stats["n_b"] == 30

    def test_no_difference(self) -> None:
        results = []
        for i in range(30):
            results.append(
                RunResult(
                    condition="a",
                    run_id=i,
                    seed=i,
                    avg_walk_time_s=2000,
                    std_walk_time_s=100,
                    avg_alignment=0.72,
                    std_alignment=0.01,
                    completed_trips=6000,
                    total_trips=6000,
                    elapsed_s=50,
                )
            )
            results.append(
                RunResult(
                    condition="b",
                    run_id=i,
                    seed=i,
                    avg_walk_time_s=2000,
                    std_walk_time_s=100,
                    avg_alignment=0.72,
                    std_alignment=0.01,
                    completed_trips=6000,
                    total_trips=6000,
                    elapsed_s=50,
                )
            )

        stats = compare_conditions(results, "a", "b")
        assert stats["significant"] == False  # noqa: E712

    def test_empty_condition(self) -> None:
        stats = compare_conditions([], "a", "b")
        assert "error" in stats

    def test_compare_walk_time(self) -> None:
        results = []
        for i in range(10):
            results.append(
                RunResult(
                    condition="a",
                    run_id=i,
                    seed=i,
                    avg_walk_time_s=2000,
                    std_walk_time_s=100,
                    avg_alignment=0.72,
                    std_alignment=0.01,
                    completed_trips=6000,
                    total_trips=6000,
                    elapsed_s=50,
                )
            )
            results.append(
                RunResult(
                    condition="b",
                    run_id=i,
                    seed=i,
                    avg_walk_time_s=2100,
                    std_walk_time_s=100,
                    avg_alignment=0.72,
                    std_alignment=0.01,
                    completed_trips=6000,
                    total_trips=6000,
                    elapsed_s=50,
                )
            )

        stats = compare_conditions(results, "a", "b", metric="avg_walk_time_s")
        assert stats["metric"] == "avg_walk_time_s"
        assert stats["difference"] > 0


# ---------------------------------------------------------------------------
# Load sample YAML config
# ---------------------------------------------------------------------------


class TestSampleConfig:
    def test_load_baseline_vs_persona(self) -> None:
        path = Path("simulation/experiments/baseline_vs_persona.yaml")
        if path.exists():
            config = ExperimentConfig.from_yaml(path)
            assert config.name == "baseline_vs_persona_v2"
            assert len(config.conditions) == 2
            assert config.n_runs == 30
