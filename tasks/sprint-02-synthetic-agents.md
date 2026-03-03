# Sprint 2 — Synthetic Agent Simulation

> **Goal**: Deploy 2,000 synthetic agents on campus graph. Run baseline simulation. Produce preliminary results.
> **Duration**: ~2 weeks (Month 1, Weeks 3-4)
> **Depends on**: Sprint 1
> **Status**: Planned
> **Phase**: 1 — Campus Digital Twin

## Tasks

### 2.1 — Synthetic Persona Generation
- [ ] Implement persona generator: sample from multivariate normal (Big Five)
- [ ] Use published Turkish BFI norms (Atak 2013 means/SDs, or international norms)
- [ ] Generate N=2,000 persona vectors
- [ ] K-means clustering: identify 5 persona clusters
- [ ] Generate Figure 5.1: Persona cluster distribution (radar chart)
- [ ] Store personas in `data/campus/synthetic_personas.parquet`

### 2.2 — Demand Model
- [ ] Define realistic campus class schedule template (8:30-18:00)
- [ ] Assign O-D pairs to agents based on class schedules
- [ ] Model departure time distributions (8:30 surge, lunch rush, etc.)
- [ ] Implement temporal demand model (peak hours, off-peak)
- [ ] Test: demand distribution matches expected campus patterns

### 2.3 — Mesa Campus Model
- [ ] Create CampusModel(mesa.Model) with Network space
- [ ] Create StudentAgent(mesa.Agent) with persona profile
- [ ] Implement agent decision cycle: origin → route selection → movement → arrival
- [ ] Implement persona-weighted route selection (uses cost function from Sprint 1)
- [ ] Add data collectors: travel time, path taken, modal split, alignment score
- [ ] Test: model runs for 1 simulated day (08:00-18:00) without errors

### 2.4 — Baseline Simulation (Utilitarian Routing)
- [ ] Run simulation with utilitarian routing (shortest path only) for all 2,000 agents
- [ ] Measure: average travel time, path overlap (congestion proxy), modal split
- [ ] Store results in `simulation/output/baseline_*.parquet`
- [ ] 30 simulation runs for statistical power

### 2.5 — Persona-Aware Simulation
- [ ] Run simulation with persona-weighted routing for all 2,000 agents
- [ ] Measure: same metrics + persona-alignment score
- [ ] Store results in `simulation/output/persona_*.parquet`
- [ ] 30 simulation runs for statistical power

### 2.6 — Preliminary Statistical Comparison
- [ ] Two-sample t-test: travel time (utilitarian vs. persona)
- [ ] χ² test: route compliance (categorical)
- [ ] Compute effect sizes (Cohen's d)
- [ ] Generate draft Table 5.1: statistical significance summary
- [ ] Generate draft Figure 5.2: route compliance by persona type

### 2.7 — Chapter 3 First Draft
- [ ] Write system architecture section (campus graph + agent framework)
- [ ] Include Figure 3.1 (campus graph) and Figure 3.2 (persona routes)
- [ ] Describe graph schema, data sources, and annotation methodology
- [ ] Save to `thesis/chapters/chapter-03-draft.md`

## Validation
- 2,000 agents complete full-day simulation in <5 minutes
- 5 distinct persona clusters identified via K-means
- Persona-aware routing produces ≥20% higher alignment score than utilitarian
- Statistical tests produce p < 0.05 for at least one metric
- All results reproducible (random seed fixed)
