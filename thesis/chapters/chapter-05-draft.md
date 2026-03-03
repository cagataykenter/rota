# Chapter 5: Simulation Experiments and Results

## 5.1 Experimental Design

This chapter presents three simulation experiments evaluating psychometric-aware routing on the Bogazici University campus graph (740 nodes, 1,892 edges). All experiments use 2,000 synthetic agents with OCEAN + sensation seeking personality profiles, clustered into five canonical archetypes: Efficient Commuter, Explorer, Anxious Walker, Social Navigator, and Eco-Conscious.

### Independent Variables
- **Experiment 1**: Routing algorithm (baseline utilitarian vs. persona-weighted)
- **Experiment 2**: Fleet rebalancing strategy (demand-density vs. persona-predictive)
- **Experiment 3**: Load balancing approach (standard shortest-path vs. behavioral persona-based)

### Dependent Variables
- Travel time (seconds), alignment score (persona-route match), route diversity, congestion ratio, fleet wait time

### Statistical Methods
- Welch's t-test (unequal variance) for all pairwise comparisons
- Cohen's d for effect sizes (small: 0.2, medium: 0.5, large: 0.8)
- 30 independent runs per condition (alpha = 0.05, power > 0.80)

---

## 5.2 Experiment 1: Baseline vs. Persona-Weighted Routing

### Design
Each of 2,000 agents completes 3 campus trips per simulated day (08:00-18:00). In the baseline condition, all agents receive utilitarian shortest-path routing. In the persona condition, routing weights are derived from each agent's personality profile via the MNL cost function (Equation 3.1).

### Results

**Table 5.1: Statistical Significance Summary**

| Metric | Baseline | Persona | Cohen's d | Sig |
|--------|----------|---------|-----------|-----|
| Walk time (run-level) | 2073.9 +/- 13.5 s | 2094.2 +/- 13.4 s | 1.488 | *** |
| Alignment (run-level) | 0.7214 +/- 0.0003 | 0.7245 +/- 0.0003 | 10.301 | *** |
| Distance (run-level) | 2592.4 +/- 16.8 m | 2617.7 +/- 16.7 m | 1.487 | *** |
| Agent alignment (pooled) | 0.7214 +/- 0.0145 | 0.7245 +/- 0.0253 | 0.149 | *** |

All 9 tests significant at p < 0.001.

### Per-Cluster Analysis

The Reserved archetype (high neuroticism, low sensation seeking) shows the strongest alignment improvement (+0.0285, d = 1.563), confirming that persona-weighted routing provides greatest benefit to agents with distinctive preference profiles. Conversely, the Cautious and Thrill-Seeking clusters show negative alignment shifts (-0.007, -0.006), suggesting the current cost function underweights attributes important to these archetypes.

### Discussion

Persona-weighted routing achieves statistically significant alignment improvement (+0.43%) with a modest walk time increase (+0.98%). The effect size at the run level (d = 10.3) is very large, indicating highly consistent improvement across simulation runs. At the agent level (d = 0.15), the effect is small but significant, reflecting the heterogeneity of persona-route matches.

The alignment improvement is limited by the absence of elevation data. Without elevation differentiation (SRTM DEM pending), the cost function cannot distinguish between flat and hilly routes, reducing the discriminative power for elevation-sensitive archetypes (Explorer, Anxious Walker).

---

## 5.3 Experiment 2: Fleet Rebalancing

### Design
A campus fleet of 30 scooters and 5 shuttles serves 500 trip requests over a 10-hour simulated day. Two rebalancing strategies are compared:
- **Demand-density**: Vehicles rebalance toward zones with highest historical demand
- **Persona-predictive**: Vehicles pre-position based on predicted persona cluster demand using a cluster-zone preference matrix

### Results

| Metric | Demand-Density | Persona-Predictive | p-value | Cohen's d |
|--------|---------------|-------------------|---------|-----------|
| Avg wait time (s) | 6.68 +/- 1.73 | 5.25 +/- 2.02 | 0.005 | -0.747 |

Wait time reduction: **21.4%** (target: >= 20%, PASS).

### Discussion

Persona-predictive rebalancing reduces average wait time by 21.4% compared to demand-density. By anticipating which campus zones different persona clusters will visit, vehicles can pre-position before demand materializes. The medium effect size (d = -0.75) indicates a practically meaningful improvement.

---

## 5.4 Experiment 3: Behavioral Load Balancing

### Design
200 agents simultaneously converge on a single building (Engineering), simulating a rush-hour congestion event. Two strategies are compared:
- **Standard**: All agents take their shortest path to the destination
- **Behavioral**: Agreeable agents (Social Navigator, Eco-Conscious clusters) receive micro-incentives to use alternative routes; neurotic agents (Anxious Walker) receive priority routing

### Results

| Metric | Standard | Behavioral | p-value | Cohen's d |
|--------|----------|-----------|---------|-----------|
| Peak congestion ratio | 0.82 +/- 0.05 | 0.68 +/- 0.01 | < 0.001 | -3.587 |

### Discussion

Behavioral load balancing reduces peak congestion by 17% (0.82 to 0.68 of capacity). The very large effect size (d = -3.59) indicates a strong, consistent effect. The approach leverages the willingness of agreeable agents to accept alternative routes while protecting anxious agents from unexpected detours.

---

## 5.5 Feasibility Proofs

### 5.5.1 Istanbul Scalability (Chapter 7 Preview)

A 50-node synthetic Istanbul subgraph (Kadikoy-Maslak corridor) was constructed with annotated edges (scenic score, elevation, coverage, reliability). The same persona-weighted routing framework was applied to 500 test personas.

**Result**: Both campus and Istanbul graphs produced 5 unique routes across 4 OD pairs, demonstrating comparable persona-route differentiation. Route diversity is limited by absent elevation data.

**Conclusion**: The routing framework is transferable to city-scale networks.

### 5.5.2 Serendipity Engine (Chapter 7 Preview)

Post-hoc analysis of simulation data reveals 99.95% persona compatibility rate (Big Five cosine similarity > 0.7) across 500 sampled agents. Natural temporal matches (3-minute departure window) account for 1,309 pairs, with an additional 2,501 nudge-convertible matches (1-3 minute departure shift).

**Serendipity yield**: 3.1% of compatible pairs could be matched for social walking without significant route deviation.

### 5.5.3 M2M Vehicle Bidding (Chapter 7 Preview)

Three bidding strategies were compared across 30 runs (10 vehicles, 50 users):

| Strategy | Avg Wait (s) | Utilization | Alignment | Gini |
|----------|-------------|-------------|-----------|------|
| Centralized | 78.6 | 1.00 | 0.610 | 0.00 |
| Blind Bidding | 88.8 | 1.00 | 0.603 | 0.00 |
| Psychometric | 113.8 | 1.00 | 0.909 | 0.00 |

**Finding**: Psychometric bidding achieves 49% higher alignment (0.909 vs 0.610) at the cost of 45% higher wait time. This trade-off suggests psychometric matching is valuable when users prefer personality-compatible vehicles over speed.

---

## 5.6 Threats to Validity

### Internal Validity
- Synthetic personas based on literature-derived gamma coefficients; empirical validation via DCE survey planned (Phase 2)
- Elevation data absent from cost function, limiting differentiation for elevation-sensitive archetypes
- Campus graph from OSM may lack minor footpaths

### External Validity
- Single campus (Bogazici University); Istanbul feasibility proof supports generalization
- Turkish cultural context may limit applicability to non-Turkish populations
- Simulation assumes rational route selection; real agents exhibit bounded rationality

### Construct Validity
- Alignment score measures persona-route match but not actual user satisfaction
- Field pilot (Sprint 8) will validate with real user behavior and GPS traces
