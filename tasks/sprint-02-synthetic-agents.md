# Sprint 2 — Synthetic Agent Simulation

> **Goal**: Deploy 2,000 synthetic agents on campus graph. Run baseline simulation. Produce preliminary results.
> **Duration**: ~2 weeks (Month 1, Weeks 3-4)
> **Depends on**: Sprint 1
> **Status**: Complete
> **Phase**: 1 — Campus Digital Twin

## Tasks

### 2.1 — Synthetic Persona Generation
- [x] Implement persona generator: sample from multivariate normal (Big Five)
- [x] Use published Turkish BFI norms (Atak 2013 means/SDs, or international norms)
- [x] Generate N=2,000 persona vectors
- [x] K-means clustering: identify 5 persona clusters
- [x] Generate Figure 5.1: Persona cluster distribution (radar chart)
- [x] Store personas in `data/campus/synthetic_personas.csv`

### 2.2 — Demand Model
- [x] Define realistic campus class schedule template (8:30-18:00)
- [x] Assign O-D pairs to agents based on class schedules
- [x] Model departure time distributions (8:30 surge, lunch rush, etc.)
- [x] Implement temporal demand model (peak hours, off-peak)
- [x] Test: demand distribution matches expected campus patterns

### 2.3 — Mesa Campus Model
- [x] Create CampusModel(mesa.Model) with Network space
- [x] Create StudentAgent(mesa.Agent) with persona profile
- [x] Implement agent decision cycle: origin → route selection → movement → arrival
- [x] Implement persona-weighted route selection (uses cost function from Sprint 1)
- [x] Add data collectors: travel time, path taken, modal split, alignment score
- [x] Test: model runs for 1 simulated day (08:00-18:00) without errors

### 2.4 — Baseline Simulation (Utilitarian Routing)
- [x] Run simulation with utilitarian routing (shortest path only) for all 2,000 agents
- [x] Measure: average travel time, path overlap (congestion proxy), modal split
- [x] Store results in `simulation/output/run_summaries.csv` + `agent_results.csv`
- [x] 30 simulation runs for statistical power

### 2.5 — Persona-Aware Simulation
- [x] Run simulation with persona-weighted routing for all 2,000 agents
- [x] Measure: same metrics + persona-alignment score
- [x] Store results in `simulation/output/run_summaries.csv` + `agent_results.csv`
- [x] 30 simulation runs for statistical power

### 2.6 — Preliminary Statistical Comparison
- [x] Two-sample t-test: travel time (utilitarian vs. persona)
- [x] χ² test: route compliance (categorical)
- [x] Compute effect sizes (Cohen's d)
- [x] Generate draft Table 5.1: statistical significance summary
- [x] Generate draft Figure 5.2: route compliance by persona type

### 2.7 — Chapter 3 First Draft
- [x] Write system architecture section (campus graph + agent framework)
- [x] Include Figure 3.1 (campus graph) and Figure 3.2 (persona routes)
- [x] Describe graph schema, data sources, and annotation methodology
- [x] Save to `thesis/chapters/chapter-03-draft.md`

## Validation
- 2,000 agents complete full-day simulation in <5 minutes
- 5 distinct persona clusters identified via K-means
- Persona-aware routing produces ≥20% higher alignment score than utilitarian
- Statistical tests produce p < 0.05 for at least one metric
- All results reproducible (random seed fixed)
