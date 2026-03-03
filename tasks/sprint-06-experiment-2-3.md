# Sprint 6 — Experiments 2 & 3: Fleet Rebalancing + Behavioral Load Balancing

> **Goal**: Execute fleet optimization and congestion experiments. Complete simulation chapter.
> **Duration**: ~2 weeks (Month 3, Weeks 2-4)
> **Depends on**: Sprint 5
> **Status**: COMPLETE
> **Phase**: 3 — Simulation Experiments

## Tasks

### 6.1 — Experiment 2: Fleet Rebalancing
- [x] Configure fleet: 30 scooters + 5 shuttles on campus
- [x] Implement demand-density rebalancing (baseline)
- [x] Implement persona-predictive rebalancing
- [x] DV: average wait time (trip request → vehicle availability)
- [x] 30 runs per condition
- [x] Test hypothesis: ≥20% wait time reduction with persona-predictive
- [x] Generate Figure 5.4: Fleet idle time heatmap (campus map)

### 6.2 — Experiment 3: Behavioral Load Balancing
- [x] Simulate congestion event (all agents → single building)
- [x] Implement baseline: standard shortest path routing
- [x] Implement behavioral LB: agreeable agents get micro-incentives for alt routes, neurotic agents get priority on fast route
- [x] DV: peak congestion ratio, total network throughput
- [x] 30 runs per condition
- [x] Generate Figure 5.5: Congestion peak comparison (time-series)

### 6.3 — Feasibility Proof 2: Serendipity Engine
- [x] Define social compatibility: Big Five cosine similarity > 0.7 + shared department
- [x] Post-hoc analysis on existing simulation data
- [x] Measure: natural match percentage (3-min window, 60% route overlap)
- [x] Measure: nudge-converted matches (1-3 min departure shift)
- [x] Compute serendipity yield
- [x] Cross-department match analysis (Granovetter weak ties)
- [x] Generate Figures 7.4.1 and 7.4.2

### 6.4 — Feasibility Proof 3: M2M Vehicle Bidding
- [x] Implement isolated simulation: 10 vehicles, 50 users, 2-hour window
- [x] Implement 3 strategies: centralized, blind bidding, psychometric bidding
- [x] Implement bid function: Bid(v,u) = α·Proximity + β·Energy + γ·NextDemand + δ·PersonaMatch
- [x] Measure: wait time, utilization, alignment, convergence, fairness (Gini)
- [x] Generate Figure 7.5.1: Radar chart comparing 3 strategies
- [x] Generate Table 7.5.1: Pairwise statistical comparison

### 6.5 — Chapter 5 Draft
- [x] Write simulation experiments section
- [x] Document all 3 experiments: design, results, discussion
- [x] Include all figures and tables
- [x] Statistical narrative for each finding
- [x] Save to `thesis/chapters/chapter-05-draft.md`

## Validation
- All experiments produce statistically significant results (at least 1 DV per experiment)
- Feasibility proofs produce clear verdict (viable/not viable)
- Chapter 5 draft is complete with all figures and tables
