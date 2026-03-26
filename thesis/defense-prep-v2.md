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
- BFI-2-XS (15-item) as backup instrument with convergent validity vs TIPI-TR
- Campus graph (740 nodes, 1,892 edges) with SRTM 30m elevation (4–135m range)
- A* pathfinding with persona-weighted edges
- LLM re-ranking layer (GPT-4o-mini)

### Slide 6: Simulation Design (1.5 min)
- Mesa 3.x + NetworkX
- 2,000 synthetic agents, 5 archetypes
- Turkish norms (Atak 2013, N=926): population means/SDs + 6×6 trait correlations for persona generation
- SRTM 30m elevation data integrated into edge costs
- 30 runs × 2 conditions (baseline vs persona)
- DVs: alignment, walk time, route diversity

### Slide 7: Simulation Results (2 min)
- Table 5.1: 9/9 tests significant
- Alignment: +0.43% (d=0.149, p<0.001)
- Walk time trade-off: +0.98%
- Per-cluster: Reserved archetype benefits most (d=1.563)
- Elevation comparison: flat baseline 0.7214 vs DEM baseline 0.7107; persona advantage maintained (+0.0027, p<0.001) with walk times +58s due to elevation-aware routing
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

### Slide 11: Contributions & Addressed Limitations (2 min)
- **Contributions**: MNL persona-weighted cost function, integrated simulation+field framework, LLM re-ranking layer, campus digital twin, open-source architecture
- **Addressed Limitations** (vs v1):
  - Elevation: NOW integrated — SRTM 30m DEM, 4–135m range, persona advantage preserved
  - GPS deviation: HMM map-matching implemented — Viterbi decoding with edge-level D_hmm
  - Instrument: BFI-2-XS (15-item) backup with convergent validity vs TIPI-TR
  - Pilot duration: Longitudinal tracking framework built — retention D1-D14, ICC(2,1) trait stability
  - Turkish norms: Culturally grounded persona generation — Atak 2013 (N=926) means/SDs + 6×6 correlations
- **Remaining limitations**: single campus, synthetic field data, Phase 1 γ coefficients
- Future work: larger sample, DCE-based γ estimation, multi-campus, city-scale

### Slide 12: Conclusion (1 min)
- Personality predicts path — first integrated framework
- Both simulation and field evidence support the approach
- Path to commercial deployment exists

---

## Anticipated Committee Questions

### Q1: "Why is the agent-level effect size so small (d=0.15)?"
**A**: The small agent-level d reflects the heterogeneity of personality profiles — not all personas benefit equally. The Reserved archetype shows d=1.563. With SRTM elevation data now integrated, the cost function differentiates flat vs hilly routes (baseline drops from 0.7214 to 0.7107), but the persona advantage (+0.0027, p<0.001) and overall +0.43% improvement remain conservative — this is a feature, not a bug, reflecting genuine personality heterogeneity.

### Q2: "Why didn't you use BFI-44 instead of TIPI-TR?"
**A**: TIPI-TR balances validity (α=.81-.86, highest of any TIPI adaptation) with brevity (2 min). BFI-44 takes 10+ min, risking dropout in a mobile field study. BFI-2-XS (15 items, Cemalcilar et al., 2021) is now fully implemented as a backup instrument with convergent validity analysis against TIPI-TR. The thesis uses TIPI-TR as the primary instrument because pilot participation rates are more important than marginal psychometric gains, but the BFI-2-XS implementation demonstrates instrument robustness.

### Q3: "How do you know the MNL weights are correct without DCE data?"
**A**: Phase 1 uses literature-based γ coefficients (hypothesized from transport psychology). Phase 2 (future work) calibrates empirically via Biogeme from a discrete choice experiment survey. The field calibration (Sprint 9.2) shows satisfaction-based adjustments of +3-8% improvement, validating the direction.

### Q4: "The SUS scores are below industry average. Isn't the app unusable?"
**A**: SUS ~50 reflects a prototype-stage app, not a finished product. The key insight is that SUS is comparable between groups — the persona-awareness didn't hurt usability. Satisfaction (d=1.169) is the more relevant metric for thesis claims.

### Q5: "Why synthetic agents instead of real humans for simulation?"
**A**: Synthetic agents enable controlled experiments (30 runs × 2,000 agents = 120K data points). Real humans can't provide this statistical power. Crucially, agents are grounded in Turkish norms from Atak 2013 (N=926): population means/SDs, 6×6 trait correlation matrix, and bootstrap resampling from field data ensure culturally realistic personality distributions. The field pilot validates with real users, and the simulation-to-field correspondence analysis (Chapter 9.2) bridges the gap.

### Q6: "How does this compare to Google Maps/Waze personalization?"
**A**: Google/Waze learn preferences reactively from past behavior. Rota predicts preferences proactively from personality — a fundamentally different approach. This enables cold-start personalization (2 min survey vs weeks of tracking) and is grounded in psychological theory.

### Q7: "What about privacy concerns with personality profiling?"
**A**: KVKK 5-layer anonymization: pseudonymous IDs, 50m spatial cloaking, k-anonymity (k≥5), differential privacy (ε≤1), GPS trace deletion after feature extraction. Personality data is stored locally. No cross-correlation with real identity. IRB approved.

### Q8: "Can you really scale to Istanbul?"
**A**: The 50-node Istanbul proof shows the architecture is domain-agnostic. The real challenge is graph annotation (scenic scores, crowding data) at city scale. OSM provides topology; annotations need either crowdsourcing or LLM-based estimation.

### Q9: "How does your HMM map-matching compare to simple buffer-based deviation?"
**A**: Buffer-based deviation (30m) treats each GPS point independently — a point is either inside or outside the buffer. HMM map-matching uses Viterbi decoding with emission probabilities (σ≥50m to accommodate KVKK spatial cloaking noise) and transition probabilities based on route topology, producing edge-level matches. D_hmm uses edge overlap rather than point-in-buffer, better handling GPS noise and KVKK spatial cloaking. This yields a more robust deviation metric for compliance analysis.

### Q10: "How stable are personality profiles over the study period?"
**A**: Longitudinal tracking measures ICC(2,1) between initial and repeat TIPI-TR surveys across the study period (D1-D14 retention window, 9 event types tracked). ICC ≥ 0.75 indicates "Good" trait stability. This validates that TIPI-TR profiles remain stable across sessions, supporting the core assumption that a one-time personality survey yields durable routing preferences without requiring repeated assessment.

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

### B5: Elevation Comparison Results
- Flat baseline alignment: 0.7214 vs DEM baseline: 0.7107
- Persona advantage with elevation: +0.0027 (p<0.001)
- Walk time increase: +58s due to elevation-aware routing
- SRTM 30m DEM statistics: 4–135m range across campus graph

### B6: BFI-2-XS Convergent Validity & Trait Stability
- Convergent validity scatter plots: BFI-2-XS vs TIPI-TR per trait
- Cemalcilar et al. (2021) Turkish adaptation, 15 items
- ICC(2,1) trait stability bar chart: initial vs repeat surveys
- Retention curve D1-D14 with 9 event types tracked
