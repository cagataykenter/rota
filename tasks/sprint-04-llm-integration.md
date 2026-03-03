# Sprint 4 — LLM Integration & Simulation Refinement

> **Goal**: Integrate LLM agent into simulation pipeline. Refine agent behaviors. Prepare for experiments.
> **Duration**: ~2 weeks (Month 2, Weeks 3-4)
> **Depends on**: Sprint 3
> **Status**: Planned
> **Phase**: 2 — Psychometric Engine

## Tasks

### 4.1 — LLM-Simulation Integration
- [ ] Integrate LLM re-ranker into Mesa simulation loop
- [ ] Implement agent group-and-distill (cluster similar agents, single LLM call per cluster)
- [ ] Benchmark: LLM calls per simulation run (target: <200 calls for 2,000 agents)
- [ ] Implement LLM response caching for identical contexts
- [ ] Test: simulation with LLM produces different routes than without LLM

### 4.2 — Weather & Event Context
- [ ] Implement weather context injection (OpenWeatherMap API or simulated)
- [ ] Implement campus event context (exam schedules, lectures, social events)
- [ ] Implement time-of-day context (darkness, rush hour)
- [ ] Test: rainy weather → LLM prioritizes covered routes
- [ ] Test: exam at destination → LLM prioritizes fastest route for neurotic agents

### 4.3 — Agent Behavior Refinement
- [ ] Implement congestion awareness (agents slow down on crowded edges)
- [ ] Implement mode switching logic (walk → scooter if available)
- [ ] Implement departure time flexibility (some agents can leave early/late)
- [ ] Calibrate agent movement speeds by mode
- [ ] Test: congestion builds and resolves realistically

### 4.4 — Simulation Dashboard (Development Tool)
- [ ] Streamlit dashboard showing real-time simulation state
- [ ] Campus map with agent positions (pydeck ScatterplotLayer)
- [ ] Route visualization (pydeck PathLayer)
- [ ] Metrics panel: throughput, average travel time, congestion
- [ ] Persona cluster distribution (radar chart)

### 4.5 — Experiment Framework
- [ ] Create experiment config schema (YAML)
- [ ] Implement experiment runner (load config → run simulation → collect results)
- [ ] Implement multi-run executor (30 runs per condition)
- [ ] Implement result aggregation and statistical testing pipeline
- [ ] Test: experiment runner produces reproducible results across runs

## Validation
- LLM integration adds <20% to simulation runtime (vs. non-LLM)
- Group-and-distill reduces LLM calls by ≥5x
- Simulation dashboard displays real-time agent movement
- Experiment framework runs 30 experiments autonomously
