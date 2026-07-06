"""Experiment framework for simulation campaigns.

Loads experiment configs from YAML, runs multi-condition simulations,
collects results, and performs statistical testing.
"""

from __future__ import annotations

import csv
import logging
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from src.core.persona import generate_synthetic_personas

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Experiment config
# ---------------------------------------------------------------------------


@dataclass
class ExperimentCondition:
    """A single experimental condition."""

    name: str
    routing_mode: str  # "baseline", "persona", "llm", "multimodal"
    n_agents: int = 2000
    trips_per_agent: int = 3
    weather: str | None = None
    use_llm: bool = False
    top_k: int = 5


@dataclass
class ExperimentConfig:
    """Full experiment configuration."""

    name: str
    description: str
    n_runs: int = 30
    conditions: list[ExperimentCondition] = field(default_factory=list)
    output_dir: str = "simulation/output"

    @classmethod
    def from_yaml(cls, path: str | Path) -> ExperimentConfig:
        """Load experiment config from YAML file."""
        data = yaml.safe_load(Path(path).read_text())
        conditions = [ExperimentCondition(**cond) for cond in data.get("conditions", [])]
        return cls(
            name=data["name"],
            description=data.get("description", ""),
            n_runs=data.get("n_runs", 30),
            conditions=conditions,
            output_dir=data.get("output_dir", "simulation/output"),
        )

    def to_yaml(self, path: str | Path) -> None:
        """Save experiment config to YAML."""
        data = {
            "name": self.name,
            "description": self.description,
            "n_runs": self.n_runs,
            "output_dir": self.output_dir,
            "conditions": [
                {
                    "name": c.name,
                    "routing_mode": c.routing_mode,
                    "n_agents": c.n_agents,
                    "trips_per_agent": c.trips_per_agent,
                    "weather": c.weather,
                    "use_llm": c.use_llm,
                    "top_k": c.top_k,
                }
                for c in self.conditions
            ],
        }
        Path(path).write_text(yaml.dump(data, default_flow_style=False))


# ---------------------------------------------------------------------------
# Run result
# ---------------------------------------------------------------------------


@dataclass
class RunResult:
    """Result from a single simulation run."""

    condition: str
    run_id: int
    seed: int
    avg_walk_time_s: float
    std_walk_time_s: float
    avg_alignment: float
    std_alignment: float
    completed_trips: int
    total_trips: int
    elapsed_s: float
    llm_calls: int = 0
    cache_hit_rate: float = 0.0
    avg_co2_g: float = 0.0
    avg_transfers: float = 0.0
    mode_split: str = ""


# ---------------------------------------------------------------------------
# Experiment runner
# ---------------------------------------------------------------------------


@dataclass
class ExperimentRunner:
    """Runs experiments from config and collects results."""

    config: ExperimentConfig
    results: list[RunResult] = field(default_factory=list)

    def run_all(
        self,
        graph: Any,
        *,
        base_seed: int = 42,
    ) -> list[RunResult]:
        """Run all conditions × n_runs."""
        total = len(self.config.conditions) * self.config.n_runs
        logger.info(
            "Starting experiment '%s': %d conditions × %d runs = %d total",
            self.config.name,
            len(self.config.conditions),
            self.config.n_runs,
            total,
        )

        for cond in self.config.conditions:
            for run_id in range(self.config.n_runs):
                seed = base_seed + run_id
                result = self._run_single(graph, cond, run_id, seed)
                self.results.append(result)

                if (run_id + 1) % 10 == 0:
                    logger.info(
                        "  %s: %d/%d runs complete",
                        cond.name,
                        run_id + 1,
                        self.config.n_runs,
                    )

        return self.results

    def _run_single(
        self,
        graph: Any,
        cond: ExperimentCondition,
        run_id: int,
        seed: int,
    ) -> RunResult:
        """Run a single simulation."""
        rng = np.random.default_rng(seed)
        personas = generate_synthetic_personas(cond.n_agents, rng=rng)

        start = time.monotonic()

        if cond.routing_mode == "multimodal":
            from simulation.models.multimodal_campus_model import (
                MultiModalCampusModel,
            )

            model = MultiModalCampusModel(
                graph,
                personas,
                trips_per_agent=cond.trips_per_agent,
                seed=seed,
            )
        elif cond.use_llm:
            from simulation.models.llm_campus_model import LLMCampusModel

            model = LLMCampusModel(
                graph,
                personas,
                trips_per_agent=cond.trips_per_agent,
                use_llm=True,
                top_k=cond.top_k,
                weather=cond.weather,
                seed=seed,
            )
        else:
            from simulation.models.campus_model import CampusModel

            use_persona = cond.routing_mode == "persona"
            model = CampusModel(
                graph,
                personas,
                trips_per_agent=cond.trips_per_agent,
                use_persona_routing=use_persona,
                seed=seed,
            )

        model.run_day()
        elapsed = time.monotonic() - start
        summary = model.get_results_summary()

        import json as _json

        # Multi-modal models use avg_time_s; walk-only uses avg_walk_time_s
        avg_time = summary.get("avg_time_s", summary.get("avg_walk_time_s", 0))
        std_time = summary.get("std_time_s", summary.get("std_walk_time_s", 0))
        mode_split = summary.get("mode_split", {})

        return RunResult(
            condition=cond.name,
            run_id=run_id,
            seed=seed,
            avg_walk_time_s=avg_time,
            std_walk_time_s=std_time,
            avg_alignment=summary["avg_alignment"],
            std_alignment=summary["std_alignment"],
            completed_trips=summary["completed_trips"],
            total_trips=summary["total_trips"],
            elapsed_s=elapsed,
            llm_calls=summary.get("llm_calls", 0),
            cache_hit_rate=summary.get("cache_hit_rate", 0.0),
            avg_co2_g=summary.get("avg_co2_g", 0.0),
            avg_transfers=summary.get("avg_transfers", 0.0),
            mode_split=_json.dumps(mode_split) if mode_split else "",
        )

    def save_results(self, path: str | Path | None = None) -> Path:
        """Save results to CSV."""
        if path is None:
            output_dir = Path(self.config.output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            path = output_dir / f"{self.config.name}_results.csv"

        path = Path(path)
        fieldnames = [
            "condition",
            "run_id",
            "seed",
            "avg_walk_time_s",
            "std_walk_time_s",
            "avg_alignment",
            "std_alignment",
            "completed_trips",
            "total_trips",
            "elapsed_s",
            "llm_calls",
            "cache_hit_rate",
        ]

        with open(path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in self.results:
                writer.writerow(
                    {
                        "condition": r.condition,
                        "run_id": r.run_id,
                        "seed": r.seed,
                        "avg_walk_time_s": round(r.avg_walk_time_s, 2),
                        "std_walk_time_s": round(r.std_walk_time_s, 2),
                        "avg_alignment": round(r.avg_alignment, 6),
                        "std_alignment": round(r.std_alignment, 6),
                        "completed_trips": r.completed_trips,
                        "total_trips": r.total_trips,
                        "elapsed_s": round(r.elapsed_s, 2),
                        "llm_calls": r.llm_calls,
                        "cache_hit_rate": round(r.cache_hit_rate, 4),
                    }
                )

        logger.info("Results saved to %s", path)
        return path


# ---------------------------------------------------------------------------
# Statistical testing
# ---------------------------------------------------------------------------


def compare_conditions(
    results: list[RunResult],
    condition_a: str,
    condition_b: str,
    metric: str = "avg_alignment",
) -> dict[str, Any]:
    """Compare two conditions using Welch's t-test and Cohen's d."""
    from scipy import stats

    a_vals = [getattr(r, metric) for r in results if r.condition == condition_a]
    b_vals = [getattr(r, metric) for r in results if r.condition == condition_b]

    if not a_vals or not b_vals:
        return {"error": "No data for one or both conditions"}

    a_arr = np.array(a_vals)
    b_arr = np.array(b_vals)

    t_stat, p_value = stats.ttest_ind(a_arr, b_arr, equal_var=False)
    pooled_std = np.sqrt((a_arr.std() ** 2 + b_arr.std() ** 2) / 2)
    cohens_d = (b_arr.mean() - a_arr.mean()) / pooled_std if pooled_std > 0 else 0

    return {
        "condition_a": condition_a,
        "condition_b": condition_b,
        "metric": metric,
        "mean_a": float(a_arr.mean()),
        "mean_b": float(b_arr.mean()),
        "std_a": float(a_arr.std()),
        "std_b": float(b_arr.std()),
        "difference": float(b_arr.mean() - a_arr.mean()),
        "t_statistic": float(t_stat),
        "p_value": float(p_value),
        "cohens_d": float(cohens_d),
        "significant": p_value < 0.05,
        "n_a": len(a_vals),
        "n_b": len(b_vals),
    }
