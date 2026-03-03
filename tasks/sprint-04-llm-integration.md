# Sprint 4 — LLM Integration & Simulation Refinement

> **Goal**: Integrate LLM agent into simulation pipeline. Refine agent behaviors. Prepare for experiments.
> **Duration**: ~2 weeks (Month 2, Weeks 3-4)
> **Depends on**: Sprint 3
> **Status**: COMPLETE
> **Phase**: 2 — Psychometric Engine

## Tasks

### 4.1 — LLM-Simulation Integration
- [x] Integrate LLM re-ranker into Mesa simulation loop
- [x] Implement agent group-and-distill (cluster similar agents, single LLM call per cluster)
- [x] Benchmark: LLM calls per simulation run (target: <200 calls for 2,000 agents)
- [x] Implement LLM response caching for identical contexts
- [x] Test: simulation with LLM produces different routes than without LLM

### 4.2 — Weather & Event Context
- [x] Implement weather context injection (OpenWeatherMap API or simulated)
- [x] Implement campus event context (exam schedules, lectures, social events)
- [x] Implement time-of-day context (darkness, rush hour)
- [x] Test: rainy weather → LLM prioritizes covered routes
- [x] Test: exam at destination → LLM prioritizes fastest route for neurotic agents

### 4.3 — Agent Behavior Refinement
- [x] Implement congestion awareness (agents slow down on crowded edges)
- [x] Implement mode switching logic (walk → scooter if available)
- [x] Implement departure time flexibility (some agents can leave early/late)
- [x] Calibrate agent movement speeds by mode
- [x] Test: congestion builds and resolves realistically

### 4.4 — Simulation Dashboard (Development Tool)
- [x] Streamlit dashboard showing real-time simulation state
- [x] Campus map with agent positions (pydeck ScatterplotLayer)
- [x] Route visualization (pydeck PathLayer)
- [x] Metrics panel: throughput, average travel time, congestion
- [x] Persona cluster distribution (radar chart)

### 4.5 — Experiment Framework
- [x] Create experiment config schema (YAML)
- [x] Implement experiment runner (load config → run simulation → collect results)
- [x] Implement multi-run executor (30 runs per condition)
- [x] Implement result aggregation and statistical testing pipeline
- [x] Test: experiment runner produces reproducible results across runs

## Validation
- LLM integration adds <20% to simulation runtime (vs. non-LLM)
- Group-and-distill reduces LLM calls by ≥5x
- Simulation dashboard displays real-time agent movement
- Experiment framework runs 30 experiments autonomously
