#!/usr/bin/env python3
"""Run baseline and persona-aware simulations for Sprint 2 comparison.

Executes N simulation runs for each condition:
  - Baseline: all agents use balanced (0.5) persona → shortest-path routing
  - Persona: each agent uses their actual persona → persona-weighted routing

Outputs:
  - simulation/output/run_summaries.csv — per-run aggregate metrics
  - simulation/output/agent_results.csv — per-agent per-run details
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import functools

import numpy as np
import pandas as pd

from simulation.models.campus_model import CampusModel
from src.core.graph import load_campus_graph
from src.core.persona import PersonaProfile

# Force unbuffered stdout for progress monitoring
print = functools.partial(print, flush=True)  # type: ignore[assignment]

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

N_AGENTS = 2000
N_RUNS = 30
TRIPS_PER_AGENT = 3
BASE_SEED = 42
OUTPUT_DIR = Path("simulation/output")


def load_personas() -> list[PersonaProfile]:
    """Load pre-generated personas from CSV."""
    df = pd.read_csv("data/campus/synthetic_personas.csv")
    personas = []
    for _, row in df.iterrows():
        personas.append(
            PersonaProfile(
                openness=row["openness"],
                conscientiousness=row["conscientiousness"],
                extraversion=row["extraversion"],
                agreeableness=row["agreeableness"],
                neuroticism=row["neuroticism"],
                sensation_seeking=row["sensation_seeking"],
            )
        )
    return personas


def run_single(
    graph,
    personas: list[PersonaProfile],
    *,
    use_persona_routing: bool,
    seed: int,
) -> tuple[dict, list[dict]]:
    """Run a single simulation and return summary + agent-level results."""
    model = CampusModel(
        graph,
        personas,
        trips_per_agent=TRIPS_PER_AGENT,
        use_persona_routing=use_persona_routing,
        seed=seed,
    )
    model.run_day()
    summary = model.get_results_summary()

    # Per-agent results
    agent_rows = []
    for a in model.agents:
        agent_rows.append(
            {
                "n_completed": len(a.completed_routes),
                "total_walk_time_s": a.total_walk_time,
                "total_distance_m": a.total_distance,
                "avg_alignment": (
                    float(np.mean(a.alignment_scores)) if a.alignment_scores else 0.0
                ),
                "persona_o": a.persona.openness,
                "persona_c": a.persona.conscientiousness,
                "persona_e": a.persona.extraversion,
                "persona_a": a.persona.agreeableness,
                "persona_n": a.persona.neuroticism,
                "persona_ss": a.persona.sensation_seeking,
            }
        )

    return summary, agent_rows


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading campus graph...")
    graph = load_campus_graph()
    print(f"  {graph.number_of_nodes()} nodes, {graph.number_of_edges()} edges")

    print(f"Loading {N_AGENTS} personas...")
    personas = load_personas()[:N_AGENTS]
    print(f"  Loaded {len(personas)} personas")

    run_summaries = []
    agent_results = []

    conditions = [
        ("baseline", False),
        ("persona", True),
    ]

    for condition_name, use_persona in conditions:
        print(f"\n{'=' * 60}")
        print(f"Running {N_RUNS} {condition_name} simulations...")
        print(f"{'=' * 60}")

        for run_id in range(N_RUNS):
            seed = BASE_SEED + run_id
            t0 = time.time()
            summary, agents = run_single(
                graph,
                personas,
                use_persona_routing=use_persona,
                seed=seed,
            )
            elapsed = time.time() - t0

            # Add metadata to summary
            summary["condition"] = condition_name
            summary["run_id"] = run_id
            summary["seed"] = seed
            summary["elapsed_s"] = round(elapsed, 1)
            run_summaries.append(summary)

            # Add metadata to agent results
            for i, row in enumerate(agents):
                row["condition"] = condition_name
                row["run_id"] = run_id
                row["agent_id"] = i
            agent_results.extend(agents)

            # Progress
            rate = f"{elapsed:.1f}s"
            print(
                f"  Run {run_id + 1:2d}/{N_RUNS}: "
                f"completed={summary['completed_trips']}/{summary['total_trips']} "
                f"avg_time={summary['avg_walk_time_s']:.0f}s "
                f"avg_align={summary['avg_alignment']:.3f} "
                f"[{rate}]"
            )

    # Save results
    print(f"\nSaving results to {OUTPUT_DIR}/...")
    df_summaries = pd.DataFrame(run_summaries)
    df_summaries.to_csv(OUTPUT_DIR / "run_summaries.csv", index=False)
    print(f"  run_summaries.csv: {len(df_summaries)} rows")

    df_agents = pd.DataFrame(agent_results)
    df_agents.to_csv(OUTPUT_DIR / "agent_results.csv", index=False)
    print(f"  agent_results.csv: {len(df_agents)} rows")

    # Quick comparison
    print(f"\n{'=' * 60}")
    print("Quick comparison:")
    print(f"{'=' * 60}")
    for condition in ["baseline", "persona"]:
        mask = df_summaries["condition"] == condition
        sub = df_summaries[mask]
        print(f"\n  {condition.upper()} ({len(sub)} runs):")
        print(
            f"    Avg walk time:  {sub['avg_walk_time_s'].mean():.1f} "
            f"± {sub['avg_walk_time_s'].std():.1f} s"
        )
        print(f"    Avg distance:   {sub['avg_distance_m'].mean():.1f} m")
        print(
            f"    Avg alignment:  {sub['avg_alignment'].mean():.4f} "
            f"± {sub['avg_alignment'].std():.4f}"
        )
        print(f"    Completion:     {sub['completion_rate'].mean() * 100:.1f}%")

    print("\nDone.")


if __name__ == "__main__":
    main()
