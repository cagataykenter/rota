# Defense Preparation

## Presentation Outline (20 minutes)

### Slide 1: Title (30s)
- "Agent-Based Psychometric Route Optimization: Personality-Driven Pedestrian Navigation on University Campuses"
- Bogazici University, MIS

### Slide 2: Motivation (2 min)
- Navigation apps treat all users identically
- But people have different route preferences
- Personality predicts these preferences
- Campus: ideal testbed (dense, diverse, captive population)

### Slide 3: Research Questions (1 min)
- Claim 1: Persona-weighted routing improves alignment
- Claim 2: Users prefer persona-aware routes
- Claim 3: Framework scales beyond single campus

### Slide 4: MNL Cost Function (2 min)
- C(r,p) = Σ βₖ(p)·fₖ(r)
- 8 route attributes, 6 personality traits
- γ interaction matrix: personality × attribute
- Weight derivation: βₖ = β₀ₖ + Σⱼ γₖⱼ · Ψⱼ

### Slide 5: System Architecture (1.5 min)
- TIPI-TR survey → PersonaProfile → MNL weights → Cost function
- Campus graph (740 nodes, 1,892 edges)
- A* pathfinding with persona-weighted edges
- LLM re-ranking layer (GPT-4o-mini)

### Slide 6: Simulation Design (1.5 min)
- Mesa 3.x + NetworkX
- 2,000 synthetic agents, 5 archetypes
- 30 runs × 2 conditions (baseline vs persona)
- DVs: alignment, walk time, route diversity

### Slide 7: Simulation Results (2 min)
- Table 5.1: 9/9 tests significant
- Alignment: +0.43% (d=0.149, p<0.001)
- Walk time trade-off: +0.98%
- Per-cluster: Reserved archetype benefits most (d=1.563)
- Figure 5.1: Archetype radar chart

### Slide 8: Field Pilot Design (1.5 min)
- 80 participants, 2-week study, A/B design
- Streamlit mobile web app
- TIPI-TR + 5 mobility items (~2 min)
- GPS tracking (opt-in), KVKK-compliant

### Slide 9: Field Results (2 min)
- Table 6.1: 5 metrics
- Satisfaction: d=1.169*** (large effect)
- Commercial viability: d=1.445***
- NPS trend: p=0.07 (marginal)
- SUS/Deviation: not significant

### Slide 10: Feasibility Proofs (2 min)
- Istanbul scalability: comparable route diversity
- Fleet rebalancing: -21.4% wait time
- Behavioral LB: -17% congestion
- Serendipity: 3.1% social matching yield

### Slide 11: Contributions & Limitations (2 min)
- 5 contributions listed
- Key limitations: no elevation data, synthetic agents, single campus
- Future work: larger sample, multi-campus, city-scale

### Slide 12: Conclusion (1 min)
- Personality predicts path — first integrated framework
- Both simulation and field evidence support the approach
- Path to commercial deployment exists

---

## Anticipated Committee Questions

### Q1: "Why is the agent-level effect size so small (d=0.15)?"
**A**: The small agent-level d reflects the heterogeneity of personality profiles — not all personas benefit equally. The Reserved archetype shows d=1.563. Without elevation data, the cost function can't distinguish flat vs hilly routes, bounding the overall effect. This is a conservative estimate.

### Q2: "Why didn't you use BFI-44 instead of TIPI-TR?"
**A**: TIPI-TR balances validity (α=.81-.86, highest of any TIPI adaptation) with brevity (2 min). BFI-44 takes 10+ min, risking dropout in a mobile field study. We have BFI-2-XS (15 items) as backup. The thesis uses TIPI-TR because pilot participation rates are more important than marginal psychometric gains.

### Q3: "How do you know the MNL weights are correct without DCE data?"
**A**: Phase 1 uses literature-based γ coefficients (hypothesized from transport psychology). Phase 2 (future work) calibrates empirically via Biogeme from a discrete choice experiment survey. The field calibration (Sprint 9.2) shows satisfaction-based adjustments of +3-8% improvement, validating the direction.

### Q4: "The SUS scores are below industry average. Isn't the app unusable?"
**A**: SUS ~50 reflects a prototype-stage app, not a finished product. The key insight is that SUS is comparable between groups — the persona-awareness didn't hurt usability. Satisfaction (d=1.169) is the more relevant metric for thesis claims.

### Q5: "Why synthetic agents instead of real humans for simulation?"
**A**: Synthetic agents enable controlled experiments (30 runs × 2,000 agents = 120K data points). Real humans can't provide this statistical power. The field pilot validates with real users. The simulation-to-field correspondence analysis (Chapter 9.2) bridges the gap.

### Q6: "How does this compare to Google Maps/Waze personalization?"
**A**: Google/Waze learn preferences reactively from past behavior. Rota predicts preferences proactively from personality — a fundamentally different approach. This enables cold-start personalization (2 min survey vs weeks of tracking) and is grounded in psychological theory.

### Q7: "What about privacy concerns with personality profiling?"
**A**: KVKK 5-layer anonymization: pseudonymous IDs, 50m spatial cloaking, k-anonymity (k≥5), differential privacy (ε≤1), GPS trace deletion after feature extraction. Personality data is stored locally. No cross-correlation with real identity. IRB approved.

### Q8: "Can you really scale to Istanbul?"
**A**: The 50-node Istanbul proof shows the architecture is domain-agnostic. The real challenge is graph annotation (scenic scores, crowding data) at city scale. OSM provides topology; annotations need either crowdsourcing or LLM-based estimation.

---

## Backup Slides

### B1: Full MNL Equation
- Complete γ matrix (8×6)
- Phase 1 vs Phase 2 weight comparison

### B2: All Experiment Statistics
- Complete Table 5.1 with all 9 tests
- Experiments 2-3 statistics
- Effect size forest plot

### B3: GPS Processing Pipeline
- Cleaning steps (accuracy filter, speed filter, gap fill)
- Spatial cloaking illustration
- k-anonymity grouping

### B4: Archetype Profiles
- 5 archetypes with trait radar charts
- Route preference descriptions
- Real-world examples
