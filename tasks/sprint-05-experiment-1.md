# Sprint 5 — Experiment 1: Persona vs. Utilitarian Routing

> **Goal**: Execute the core A/B experiment. Generate primary thesis results.
> **Duration**: ~1.5 weeks (Month 3, Week 1-2)
> **Depends on**: Sprint 4
> **Status**: COMPLETE
> **Phase**: 3 — Simulation Experiments

## Tasks

### 5.1 — Experiment 1 Execution
- [x] Configure experiment: utilitarian (A) vs. persona-weighted (B)
- [x] IV: routing algorithm; DV: compliance, travel time, alignment, throughput
- [x] N = 2,000 agents, 5 persona clusters
- [x] 30 runs per condition (sufficient for α = 0.05)
- [x] Time window: 08:00-18:00 simulated campus day
- [x] Execute all 60 runs (30 baseline + 30 persona)

### 5.2 — Statistical Analysis
- [x] Two-sample t-test for continuous DVs (travel time, alignment score)
- [x] χ² test for compliance (categorical)
- [x] Compute Cohen's d effect sizes
- [x] Test hypothesis: ≥25% alignment improvement, ≤15% travel time increase
- [x] Generate Table 5.1: Statistical significance summary

### 5.3 — Figure Generation
- [x] Figure 5.1: Persona cluster distribution (radar chart, 5 clusters)
- [x] Figure 5.2: Route compliance by persona type (grouped bar chart)
- [x] Figure 5.3: Travel time distribution by condition (box plot, A vs. B)
- [x] All figures: 300 DPI, publication-quality, consistent style

### 5.4 — Feasibility Proof 1: Istanbul Scalability (Bonus)
- [x] Extract 50-node Istanbul subgraph (Kadıköy → Maslak corridor) from OSM
- [x] Annotate 15-20 edges (scenic_score, elevation, is_covered, reliability)
- [x] Run same persona-weighted routing with campus-calibrated weights
- [x] Compare route diversity: campus vs. Istanbul
- [x] Generate Figure 7.3.1: Side-by-side route comparison
- [x] Generate Figure 7.3.2: Route diversity index bar chart

## Validation
- 60 simulation runs complete without errors
- At least one DV shows p < 0.05
- Figures are thesis-ready (labeled, captioned, consistent style)
- Istanbul feasibility proof shows ≥ comparable route diversity
