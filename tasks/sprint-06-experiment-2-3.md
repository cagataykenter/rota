# Sprint 6 — Experiments 2 & 3: Fleet Rebalancing + Behavioral Load Balancing

> **Goal**: Execute fleet optimization and congestion experiments. Complete simulation chapter.
> **Duration**: ~2 weeks (Month 3, Weeks 2-4)
> **Depends on**: Sprint 5
> **Status**: Planned
> **Phase**: 3 — Simulation Experiments

## Tasks

### 6.1 — Experiment 2: Fleet Rebalancing
- [ ] Configure fleet: 30 scooters + 5 shuttles on campus
- [ ] Implement demand-density rebalancing (baseline)
- [ ] Implement persona-predictive rebalancing
- [ ] DV: average wait time (trip request → vehicle availability)
- [ ] 30 runs per condition
- [ ] Test hypothesis: ≥20% wait time reduction with persona-predictive
- [ ] Generate Figure 5.4: Fleet idle time heatmap (campus map)

### 6.2 — Experiment 3: Behavioral Load Balancing
- [ ] Simulate congestion event (all agents → single building)
- [ ] Implement baseline: standard shortest path routing
- [ ] Implement behavioral LB: agreeable agents get micro-incentives for alt routes, neurotic agents get priority on fast route
- [ ] DV: peak congestion ratio, total network throughput
- [ ] 30 runs per condition
- [ ] Generate Figure 5.5: Congestion peak comparison (time-series)

### 6.3 — Feasibility Proof 2: Serendipity Engine
- [ ] Define social compatibility: Big Five cosine similarity > 0.7 + shared department
- [ ] Post-hoc analysis on existing simulation data
- [ ] Measure: natural match percentage (3-min window, 60% route overlap)
- [ ] Measure: nudge-converted matches (1-3 min departure shift)
- [ ] Compute serendipity yield
- [ ] Cross-department match analysis (Granovetter weak ties)
- [ ] Generate Figures 7.4.1 and 7.4.2

### 6.4 — Feasibility Proof 3: M2M Vehicle Bidding
- [ ] Implement isolated simulation: 10 vehicles, 50 users, 2-hour window
- [ ] Implement 3 strategies: centralized, blind bidding, psychometric bidding
- [ ] Implement bid function: Bid(v,u) = α·Proximity + β·Energy + γ·NextDemand + δ·PersonaMatch
- [ ] Measure: wait time, utilization, alignment, convergence, fairness (Gini)
- [ ] Generate Figure 7.5.1: Radar chart comparing 3 strategies
- [ ] Generate Table 7.5.1: Pairwise statistical comparison

### 6.5 — Chapter 5 Draft
- [ ] Write simulation experiments section
- [ ] Document all 3 experiments: design, results, discussion
- [ ] Include all figures and tables
- [ ] Statistical narrative for each finding
- [ ] Save to `thesis/chapters/chapter-05-draft.md`

## Validation
- All experiments produce statistically significant results (at least 1 DV per experiment)
- Feasibility proofs produce clear verdict (viable/not viable)
- Chapter 5 draft is complete with all figures and tables
