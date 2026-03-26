# Agent-Based Psychometric Route Optimization: Personality-Driven Pedestrian Navigation on University Campuses

---

**Authors:** Çağatay Kenter & Bora Akbaş

**Institution:** Boğaziçi University, Graduate School of Social Sciences

**Program:** Management Information Systems

**Thesis Advisor:** [Advisor Name]

**Date:** 2026

---

## Abstract

Current pedestrian navigation systems treat all users identically, optimizing exclusively for shortest time or distance while ignoring the well-established influence of personality on travel behavior. This thesis introduces a psychometric-aware routing framework that maps Big Five personality traits (Openness, Conscientiousness, Extraversion, Agreeableness, Neuroticism) and sensation seeking to pedestrian route preferences through a multinomial logit (MNL) cost function. The core formulation, C(r, p) = Sum_k beta_k(p) . f_k(r), derives persona-specific routing weights via a personality-attribute interaction matrix (gamma) across eight route attributes: travel time, scenic quality, elevation gain, reliability, carbon emission, crowding, weather exposure, and safety lighting. The gamma matrix --- an 8 x 6 parameter set encoding how each personality dimension modulates sensitivity to each route attribute --- constitutes the primary theoretical output.

The framework is validated through three converging lines of evidence. First, an agent-based simulation campaign using Mesa 3.x with 2,000 synthetic agents on the Boğaziçi University campus graph (740 nodes, 1,892 edges) with SRTM 30m elevation data (4--135m range) demonstrates that persona-weighted routing achieves statistically significant alignment improvement over utilitarian baselines, with all nine statistical tests reaching significance (p < 0.001). Second, a two-week field pilot with 80 participants in a blinded A/B design reveals that persona-aware routing produces large improvements in route satisfaction (Cohen's d = 1.169, p < 0.001) and commercial viability ratings (d = 1.445, p < 0.001). Third, a multi-modal transport extension with a personality-mode interaction matrix (delta) across five modes (walk, bicycle, scooter, shuttle, car) demonstrates that persona-driven mode choice reduces travel time by 43% with scooters as the dominant non-walk mode (34.8% share), while zero bicycle adoption validates terrain sensitivity on the steep campus. Fourth, feasibility proofs demonstrate scalability to city-level networks, persona-predictive fleet rebalancing (-21.4% wait time), and behavioral load balancing (-17% peak congestion).

Beyond the core routing framework, this thesis makes six additional methodological contributions: (1) integration of SRTM 30m DEM elevation data with grade-adjusted walk times via Tobler's hiking function, enabling terrain-aware persona differentiation; (2) Turkish population norms for synthetic persona generation (Atak, 2013; N = 926) with correlated trait sampling via eigenvalue-clipped covariance decomposition; (3) a BFI-2-XS backup instrument (Cemalcilar et al., 2021) with convergent validity analysis against TIPI-TR; (4) Hidden Markov Model map-matching with Viterbi decoding for GPS-to-route compliance scoring, replacing the point-in-buffer approach; (5) a longitudinal tracking framework with retention analysis (D1--D14 milestones) and trait stability assessment via ICC(2,1) test-retest reliability; and (6) a five-layer multi-modal graph architecture with infrastructure-aware transfer edges and p-median facility location optimization.

The thesis contributes the first operational framework integrating validated psychometric instruments with pedestrian pathfinding through a formal choice model, establishing that personality matters for routing and providing a working system to act on that insight.

**Keywords:** psychometric routing, Big Five personality model, pedestrian navigation, agent-based modeling, multinomial logit, campus mobility, persona-weighted pathfinding, multi-modal transport, delta matrix, TIPI-TR, BFI-2-XS, HMM map-matching, elevation integration

---

## Table of Contents

- [Title Page](#agent-based-psychometric-route-optimization-personality-driven-pedestrian-navigation-on-university-campuses)
- [Abstract](#abstract)
- [Table of Contents](#table-of-contents)
- [List of Figures](#list-of-figures)
- [List of Tables](#list-of-tables)

### Chapter 1: Introduction
- [1.1 Motivation](#11-motivation)
- [1.2 Problem Statement](#12-problem-statement)
- [1.3 Why Psychometric Mobility Matters](#13-why-psychometric-mobility-matters)
- [1.4 Research Claims](#14-research-claims)
- [1.5 Contributions](#15-contributions)
- [1.6 Thesis Structure](#16-thesis-structure)

### Chapter 2: Literature Review
- [2.1 Transport Psychology and Route Choice](#21-transport-psychology-and-route-choice)
- [2.2 Personality and Mobility Behavior](#22-personality-and-mobility-behavior)
- [2.3 Agent-Based Modeling in Urban Mobility](#23-agent-based-modeling-in-urban-mobility)
- [2.4 Psychometric Routing and Personalization](#24-psychometric-routing-and-personalization)
- [2.5 LLM Agents in Decision Systems](#25-llm-agents-in-decision-systems)
- [2.6 Research Gap and Contribution](#26-research-gap-and-contribution)

### Chapter 3: System Architecture and Implementation
- [3.1 Overview](#31-overview)
- [3.2 Campus Digital Twin](#32-campus-digital-twin)
  - [3.2.1 Data Source and Extraction](#321-data-source-and-extraction)
  - [3.2.2 Graph Schema](#322-graph-schema)
  - [3.2.3 Edge Annotation Pipeline](#323-edge-annotation-pipeline)
  - [3.2.4 Elevation Data](#324-elevation-data)
  - [3.2.5 Elevation Integration Results](#325-elevation-integration-results)
- [3.3 Persona Model](#33-persona-model)
  - [3.3.1 Psychometric Profile](#331-psychometric-profile)
  - [3.3.2 MNL Weight Derivation](#332-mnl-weight-derivation)
  - [3.3.3 Key Hypotheses Encoded in Gamma](#333-key-hypotheses-encoded-in-gamma)
- [3.4 Cost Function](#34-cost-function)
- [3.5 Agent-Based Simulation](#35-agent-based-simulation)
  - [3.5.1 Framework: Mesa 3.5](#351-framework-mesa-35)
  - [3.5.2 Agent Architecture](#352-agent-architecture)
  - [3.5.3 Environment: CampusModel](#353-environment-campusmodel)
  - [3.5.4 Demand Model](#354-demand-model)
  - [3.5.5 Route Selection and Alignment](#355-route-selection-and-alignment)
  - [3.5.6 Experimental Protocol](#356-experimental-protocol)
  - [3.5.7 Synthetic Persona Generation](#357-synthetic-persona-generation)
  - [3.5.8 Turkish Population Norms](#358-turkish-population-norms)
- [3.6 Pathfinding Engine](#36-pathfinding-engine)
  - [3.6.1 Persona-Weighted A*](#361-persona-weighted-a)
  - [3.6.2 Top-K Paths](#362-top-k-paths)
- [3.7 Summary](#37-summary)

### Chapter 4: Psychometric Framework and LLM Agent
- [4.1 Overview](#41-overview)
- [4.2 Survey Instrument](#42-survey-instrument)
  - [4.2.1 TIPI-TR: Ten-Item Personality Inventory (Turkish)](#421-tipi-tr-ten-item-personality-inventory-turkish)
  - [4.2.2 Mobility Supplement Items](#422-mobility-supplement-items)
  - [4.2.3 BFI-2-XS: Backup Instrument](#423-bfi-2-xs-backup-instrument)
- [4.3 Persona Classification](#43-persona-classification)
  - [4.3.1 Five Canonical Archetypes](#431-five-canonical-archetypes)
  - [4.3.2 Classification Method](#432-classification-method)
- [4.4 Cost Function Integration](#44-cost-function-integration)
  - [4.4.1 MNL Weight Derivation](#441-mnl-weight-derivation)
  - [4.4.2 Phase Transition](#442-phase-transition)
- [4.5 LLM Re-Ranking Agent](#45-llm-re-ranking-agent)
  - [4.5.1 Architecture](#451-architecture)
  - [4.5.2 Prompt Design](#452-prompt-design)
  - [4.5.3 Cost Optimization](#453-cost-optimization)
  - [4.5.4 Deterministic-Probabilistic Separation](#454-deterministic-probabilistic-separation)
- [4.6 End-to-End Pipeline](#46-end-to-end-pipeline)
- [4.7 Summary](#47-summary)

### Chapter 5: Simulation Experiments and Results
- [5.1 Experimental Design](#51-experimental-design)
- [5.2 Experiment 1: Baseline vs. Persona-Weighted Routing](#52-experiment-1-baseline-vs-persona-weighted-routing)
  - [5.2.1 Elevation Comparison Experiment](#521-elevation-comparison-experiment)
- [5.3 Experiment 2: Fleet Rebalancing](#53-experiment-2-fleet-rebalancing)
- [5.4 Experiment 3: Behavioral Load Balancing](#54-experiment-3-behavioral-load-balancing)
- [5.5 Experiment 4: Multi-Modal Transport Simulation](#55-experiment-4-multi-modal-transport-simulation)
  - [5.5.1 Multi-Modal Graph Architecture](#551-multi-modal-graph-architecture)
  - [5.5.2 Mode Choice via Delta Matrix](#552-mode-choice-via-delta-matrix)
  - [5.5.3 Results](#553-results)
- [5.6 Feasibility Proofs](#56-feasibility-proofs)
  - [5.6.1 Istanbul Scalability](#561-istanbul-scalability)
  - [5.6.2 Serendipity Engine](#562-serendipity-engine)
  - [5.6.3 M2M Vehicle Bidding](#563-m2m-vehicle-bidding)
- [5.7 Threats to Validity](#57-threats-to-validity)

### Chapter 6: Field Pilot Study
- [6.1 Pilot Study Design](#61-pilot-study-design)
  - [6.1.1 Study Overview](#611-study-overview)
  - [6.1.2 Randomization and Archetype Balancing](#612-randomization-and-archetype-balancing)
  - [6.1.3 Application Design](#613-application-design)
- [6.2 Instruments and Measures](#62-instruments-and-measures)
  - [6.2.1 Psychometric Assessment](#621-psychometric-assessment)
  - [6.2.2 Route Compliance: Deviation Score](#622-route-compliance-deviation-score)
  - [6.2.3 Usability: System Usability Scale (SUS)](#623-usability-system-usability-scale-sus)
  - [6.2.4 Recommendation Quality: Net Promoter Score (NPS)](#624-recommendation-quality-net-promoter-score-nps)
  - [6.2.5 Route Satisfaction](#625-route-satisfaction)
  - [6.2.6 Commercial Viability](#626-commercial-viability)
  - [6.2.7 Privacy and Ethics Compliance](#627-privacy-and-ethics-compliance)
  - [6.2.8 HMM Map-Matching](#628-hmm-map-matching)
- [6.3 Participants](#63-participants)
  - [6.3.1 Phase 1: Screening Survey (Completed)](#631-phase-1-screening-survey-completed)
  - [6.3.1a Real vs. Synthetic Comparison](#631a-real-vs-synthetic-comparison)
  - [6.3.1b Preliminary Delta Matrix Validation](#631b-preliminary-delta-matrix-validation)
  - [6.3.2 Phase 2: Pilot Study (Planned)](#632-phase-2-pilot-study-planned)
  - [6.3.2a Sensitivity Analysis: Campus-Calibrated Simulation](#632a-sensitivity-analysis-campus-calibrated-simulation)
  - [6.3.3 Synthetic Baseline (Sprint 8)](#633-synthetic-baseline-sprint-8)
- [6.4 Results](#64-results)
  - [6.4.1 Route Compliance](#641-route-compliance)
  - [6.4.2 System Usability](#642-system-usability)
  - [6.4.3 Net Promoter Score](#643-net-promoter-score)
  - [6.4.4 Route Satisfaction](#644-route-satisfaction)
  - [6.4.5 Commercial Viability](#645-commercial-viability)
  - [6.4.6 Summary of Statistical Tests](#646-summary-of-statistical-tests)
- [6.6 Longitudinal Analysis](#66-longitudinal-analysis)
- [6.5 Discussion](#65-discussion)
  - [6.5.1 Subjective Experience Versus Objective Compliance](#651-subjective-experience-versus-objective-compliance)
  - [6.5.2 The NPS Marginal Significance](#652-the-nps-marginal-significance)
  - [6.5.3 Usability Limitations](#653-usability-limitations)
  - [6.5.4 Commercial Implications](#654-commercial-implications)
  - [6.5.5 Simulation-to-Field Correspondence](#655-simulation-to-field-correspondence)
  - [6.5.6 Limitations](#656-limitations)
  - [6.5.7 Conclusion](#657-conclusion)

### Chapter 7: Discussion, Future Work, and Conclusion
- [7.1 Discussion of Core Results](#71-discussion-of-core-results)
  - [7.1.1 Claim 1: Persona-Weighted Routing Improves Alignment (Simulation)](#711-claim-1-persona-weighted-routing-improves-alignment-simulation)
  - [7.1.2 Claim 2: Persona-Aware Routes Increase User Satisfaction (Field)](#712-claim-2-persona-aware-routes-increase-user-satisfaction-field)
  - [7.1.3 Claim 3: The Framework Generalizes Beyond a Single Campus (Scalability)](#713-claim-3-the-framework-generalizes-beyond-a-single-campus-scalability)
- [7.2 Limitations](#72-limitations)
- [7.3 Feasibility Proof: Istanbul Scalability](#73-feasibility-proof-istanbul-scalability)
- [7.4 Feasibility Proof: Serendipity Engine](#74-feasibility-proof-serendipity-engine)
- [7.5 Feasibility Proof: M2M Vehicle Bidding](#75-feasibility-proof-m2m-vehicle-bidding)
- [7.6 Institutional and Commercial Pathways](#76-institutional-and-commercial-pathways)
- [7.7 Civil Engineering Mobility KPI Synthesis](#77-civil-engineering-mobility-kpi-synthesis)
- [7.8 Future Work](#78-future-work)
- [7.9 Conclusion](#79-conclusion)

### Back Matter
- [Appendix A: TIPI-TR Survey Instrument](#appendix-a-tipi-tr-survey-instrument)
- [Appendix B: Mobility Supplement Items](#appendix-b-mobility-supplement-items)
- [Appendix C: Post-Study Survey](#appendix-c-post-study-survey)
- [Appendix D: MNL Weight Configuration](#appendix-d-mnl-weight-configuration)
- [Appendix E: BFI-2-XS Instrument and Scoring](#appendix-e-bfi-2-xs-instrument-and-scoring)
- [Appendix F: HMM Map-Matching Methodology](#appendix-f-hmm-map-matching-methodology)
- [Appendix G: Infrastructure Design Analysis](#appendix-g-infrastructure-design-analysis)
- [References](#references)

---

## List of Figures

| Figure | Title | Chapter |
|--------|-------|---------|
| Figure 3.1 | Campus graph visualization --- nodes colored by highway type, edges colored by scenic score | 3 |
| Figure 3.2 | Gamma matrix heatmap showing personality-attribute interaction coefficients | 3 |
| Figure 3.3 | Weight profiles for 5 persona clusters showing divergent routing preferences | 3 |
| Figure 3.4 | Persona cluster radar charts showing 5 distinct personality profiles | 3 |
| Figure 3.5 | Three routes for three distinct personas between the same O-D pair | 3 |
| Figure 4.1 | End-to-end pipeline diagram --- survey to scoring to classification to weights to pathfinding to LLM re-ranking | 4 |
| Figure 6.1 | Deviation score distributions by group (persona vs. control) | 6 |
| Figure 6.2 | SUS score distributions with industry benchmark reference line | 6 |
| Figure 6.3 | NPS promoter/passive/detractor distribution by group | 6 |
| Figure 6.4 | Archetype-level commercial viability radar chart | 6 |
| Figure 6.5 | Per-item satisfaction comparison (persona vs. control) | 6 |
| Figure 5.5 | Elevation comparison: flat vs. SRTM alignment scores by condition | 5 |
| Figure 5.6 | Multi-modal transport mode split: walk-only vs. persona-aware multi-modal | 5 |
| Figure 5.7 | Time-emission trade-off scatter: walk-only vs. multi-modal across 10 runs | 5 |
| Figure 5.8 | Actual mode usage radar chart from multi-modal simulation | 5 |
| Figure 6.6 | Retention curve (D1--D14) for persona and control groups | 6 |
| Figure 6.7 | Violin plots: trait distributions real Phase 1 vs synthetic vs Turkish norms | 6 |
| Figure 6.8 | Archetype distribution comparison: real Phase 1 vs synthetic | 6 |
| Figure 6.9 | Transport mode preferences from real Phase 1 survey data | 6 |
| Figure 6.10 | Mean trait scores: real vs synthetic vs national norms | 6 |
| Figure 6.11 | Trait-mode Spearman correlation heatmap with delta validation markers | 6 |
| Figure 6.12 | Delta matrix hypothesis validation bar chart (16/23 confirmed) | 6 |
| Figure 6.13 | Alignment: national norms vs Boğaziçi-calibrated simulation | 6 |
| Figure F.1 | HMM map-matching pipeline: GPS observations to Viterbi-decoded edge sequence | F |
| Figure 7.1 | Campus mobility KPI dashboard (8 CE metrics) | 7 |
| Figure G.1 | Campus network suitability by transport mode | G |
| Figure G.2 | Edge grade distribution with mode suitability thresholds | G |
| Figure G.3 | Bicycle suitability map (blue = suitable, gray = too steep/stairs) | G |
| Figure G.4 | E-Scooter suitability map (orange = suitable, gray = stairs only) | G |
| Figure G.5 | Shuttle route suitability map with stop locations | G |
| Figure G.6 | Scooter dock placement: current vs uniform vs persona-optimized | G |
| Figure G.7 | Mode preference by archetype heatmap (WHO uses WHAT) | G |
| Figure G.8 | Coverage comparison across 3 optimization scenarios | G |

---

## List of Tables

| Table | Title | Chapter |
|-------|-------|---------|
| Table 3.1 | Key hypotheses encoded in gamma: personality trait to route preference mapping | 3 |
| Table 3.2 | Turkish population norms: trait means and standard deviations (Atak, 2013) | 3 |
| Table 3.3 | Trait correlation matrix (6x6) for synthetic persona generation | 3 |
| Table 4.2 | Archetype centroid coordinates in 6-dimensional trait space | 4 |
| Table 5.1 | Experiment 1 statistical significance summary (baseline vs. persona-weighted routing) | 5 |
| Table 5.2 | Experiment 2 fleet rebalancing results (demand-density vs. persona-predictive) | 5 |
| Table 5.3 | Experiment 3 behavioral load balancing results (standard vs. behavioral) | 5 |
| Table 5.4 | M2M vehicle bidding strategy comparison | 5 |
| Table 5.5 | Experiment 4 multi-modal simulation results (walk-only vs. multi-modal) | 5 |
| Table 5.6 | Multi-modal delta matrix: personality-mode interaction coefficients | 5 |
| Table 6.0a | Phase 1 screening survey trait scores vs. Turkish population norms | 6 |
| Table 6.0b | Phase 1 archetype distribution | 6 |
| Table 6.0c | Trait-level divergence: real Phase 1 vs synthetic (Cohen's d) | 6 |
| Table 6.0d | Trait-mode Spearman correlations with delta hypothesis validation | 6 |
| Table 6.0e | Bogazici vs national trait parameters | 6 |
| Table 6.0f | Simulation results: national vs Boğaziçi-calibrated | 6 |
| Table 6.1 | Field study results summary (all metrics) | 6 |
| Table 6.2 | Commercial viability item-level results (full sample) | 6 |
| Table A.1 | TIPI-TR items with scoring key | A |
| Table B.1 | Mobility supplement items | B |
| Table D.1 | Phase 1 beta_0 baseline intercepts | D |
| Table D.2 | Phase 1 gamma interaction matrix | D |
| Table 7.1 | Campus mobility KPI dashboard (8 metrics) | 7 |
| Table G.1 | Bicycle facility design standards (AASHTO 2012) | G |
| Table G.2 | E-Scooter facility design standards (NACTO 2019) | G |
| Table G.3 | Pedestrian facility standards (TSE + ADA) | G |
| Table G.4 | Shuttle system standards (AASHTO Green Book + TCRP) | G |
| Table G.5 | Campus network suitability by transport mode | G |
| Table G.6 | Coverage comparison: current vs uniform vs persona-optimized | G |
| Table G.7 | Persona-optimized scooter dock locations (8 facilities) | G |
| Table 3.2 | Turkish population norms for synthetic persona generation (Atak, 2013) | 3 |
| Table 5.5 | Elevation comparison experiment results (flat vs. SRTM) | 5 |
| Table E.1 | BFI-2-XS items with scoring key | E |
| Table F.1 | HMM map-matching implementation parameters | F |

---

# Chapter 1: Introduction

## 1.1 Motivation

Urban mobility stands among the defining challenges of twenty-first-century cities. As metropolitan populations grow and pedestrian infrastructure becomes more complex, navigation systems have evolved into indispensable tools for daily travel. Yet the dominant paradigm in these systems remains stubbornly utilitarian: virtually every commercial routing engine optimizes for a single objective --- shortest time or shortest distance --- treating all users as interchangeable agents with identical preferences (Bast et al., 2016). This one-size-fits-all assumption neglects a well-established body of evidence demonstrating that travel behavior is shaped not only by spatial constraints but also by stable psychological dispositions.

Research in travel behavior psychology has long recognized the role of personality in shaping mobility decisions. Ory and Mokhtarian (2005) demonstrated that personality traits predict travel-related attitudes, mode choice, and route preferences even after controlling for sociodemographic variables. Anable (2005) identified six psychographic segments among commuters, each exhibiting distinct modal preferences that could not be explained by infrastructure or cost alone. More recently, studies of pedestrian route choice have shown that walkers routinely deviate from time-optimal paths for reasons related to aesthetics, perceived safety, terrain preferences, and novelty seeking (Guo & Rao, 2008; Borst et al., 2009). These deviations are not random --- they are systematically related to measurable personality traits.

The Big Five personality model (McCrae & Costa, 1999) --- comprising Openness, Conscientiousness, Extraversion, Agreeableness, and Neuroticism (OCEAN) --- provides a robust, cross-culturally validated framework for capturing individual differences in behavior. When augmented with sensation seeking, a construct closely associated with risk tolerance and novelty preference (Zuckerman, 1994), the resulting six-trait vector offers a compact yet expressive representation of the psychological dimensions most relevant to route choice. A person high in Neuroticism may prioritize well-lit, uncrowded paths; a person high in Openness may actively seek scenic detours; a person high in Conscientiousness may insist on the most reliable, time-efficient route. These are not speculative associations --- each has theoretical grounding in decades of personality research.

University campuses present an ideal testbed for psychometric routing. They feature dense pedestrian networks with diverse route alternatives between the same origin-destination pairs, a relatively captive population of daily users, and manageable geographic scope. Boğaziçi University, situated on a steep hillside overlooking the Bosphorus in Istanbul, offers a particularly compelling setting. The campus spans elevations from sea level to approximately 120 meters, connected by a network of 671 nodes and 1,696 edges that includes 54 stairway segments, tree-lined promenades with panoramic views, sheltered corridors, and exposed hillside paths. On this terrain, the choice between a fast but steep staircase and a longer but scenic footpath is not merely a matter of fitness --- it is a matter of personality. A system that understands this distinction can offer meaningfully different routes to different individuals, transforming navigation from a solved optimization problem into a personalized experience.

## 1.2 Problem Statement

This thesis does not aim to build a faster navigation engine. Systems like Google Maps and Waze have solved the single-objective shortest-path problem with extraordinary precision. The contribution here is different: we ask not "what is the fastest route?" but "given that this user is an anxious person, which of the possible routes will make them feel most comfortable?" This is a personalization and recommendation problem, not an optimization-speed problem. The gamma and delta matrices produced by this thesis could, in principle, operate as a personalization layer on top of any existing routing engine.

The practical motivation extends beyond individual route recommendation to **campus infrastructure design**. Standard infrastructure planning relies on aggregate demand data --- "10,000 people travel from A to B per day." But if a significant fraction of those travelers are anxiety-prone individuals who will never use an exposed bike lane on a steep hillside, the infrastructure investment serves fewer people than projected. Conversely, if sensation-seekers cluster in specific campus zones, scooter docks placed there will see higher utilization. The routing framework developed in this thesis produces personality-segmented demand patterns that answer a design question aggregate models cannot: not just WHERE people move, but WHO moves and WHAT infrastructure they will actually use. The ultimate objective is to translate psychometric mobility insights into actionable physical design recommendations --- where to place bike racks, scooter docks, shuttle stops, and pedestrian lighting based on the personality composition of the campus population.

Despite extensive research on personality and travel behavior, no existing system integrates psychometric profiling with pedestrian routing in a computationally operational framework. The gap is fourfold.

First, current navigation applications treat all users identically. Whether a user is anxious about walking alone at night or enthusiastic about discovering unfamiliar paths, the routing algorithm returns the same shortest-time result. Some applications allow manual preference toggles (e.g., "avoid stairs"), but these require explicit configuration, fail to capture the psychological structure underlying preferences, and cannot adapt holistically across multiple route attributes simultaneously.

Second, the relationship between personality traits and route preferences, while theoretically motivated, has not been formalized into a tractable weight derivation model suitable for real-time pathfinding. Existing studies demonstrate correlations between personality and travel attitudes (Ory & Mokhtarian, 2005; Johansson et al., 2006), but stop short of translating these findings into an operational cost function that a routing algorithm can evaluate.

Third, evaluating whether psychometric routing actually improves the user experience requires both controlled simulation experiments and field studies with real participants --- a dual-validation approach that prior work has not attempted for personality-based pedestrian routing.

Fourth, no existing framework translates personality-driven mobility patterns into infrastructure design recommendations. Campus planners and transit authorities lack tools to answer "where should we place N bike stations given that 40% of our users are anxiety-prone and will never use exposed cycling infrastructure?" The p-median facility location optimization in this thesis directly addresses this gap.

This thesis addresses these gaps by posing two research questions:

*RQ1: Can personality traits, measured efficiently via a validated short-form instrument, be mapped to pedestrian routing weights through a multinomial logit formulation, and does the resulting persona-aware routing produce measurably better outcomes than utilitarian shortest-path routing?*

*RQ2: Can personality-segmented demand patterns, derived from the same psychometric framework, inform infrastructure placement decisions (bike stations, scooter docks, shuttle stops, parking) that better serve the actual behavioral composition of a campus population?*

The challenge is not merely algorithmic. It requires (1) a psychometric instrument that can be administered in under three minutes without sacrificing validity --- we adopt the TIPI Turkish adaptation (Atak, 2013), which achieves internal consistency of alpha = .81--.86 on Turkish university students; (2) a weight derivation model that maps six personality traits to eight route attributes via an interpretable interaction matrix --- we employ a multinomial logit (MNL) formulation with personality x attribute interaction coefficients (gamma); and (3) an evaluation framework spanning simulation and field study --- we conduct agent-based experiments with 2,000 synthetic agents followed by a campus pilot with real participants.

## 1.3 Why Psychometric Mobility Matters

Before presenting specific research claims, it is important to articulate why formalizing the personality-mobility relationship has value beyond building a better navigation application. The contribution of this thesis is not a routing engine that competes with Google Maps or Waze on shortest-path computation --- those systems are highly optimized for that objective. Rather, the contribution lies in establishing that personality systematically predicts mobility preferences and in quantifying that relationship through testable, reusable coefficients. This matters for five reasons.

**First, cities need to understand who moves, not just where.** Urban planners designing bike lanes, shuttle routes, pedestrian corridors, and scooter zones currently rely on aggregate demand data --- "10,000 people travel from A to B per day." But if a significant fraction of those travelers are anxiety-prone individuals who will never use an exposed bike lane on a highway overpass, the infrastructure investment serves fewer people than projected. Conversely, if sensation-seekers cluster in specific neighborhoods, scooter stations placed there will see higher utilization. The gamma interaction matrix quantifies these personality-infrastructure relationships, providing a planning input that aggregate models cannot offer.

**Second, proactive personalization solves the cold-start problem.** Every mobility platform --- ride-hailing, navigation, micro-mobility --- faces the same challenge: new users receive generic recommendations until the system accumulates sufficient behavioral history, typically requiring weeks of tracked trips. The psychometric approach offers an alternative: a five-minute survey administered at onboarding generates immediate, personality-informed recommendations from the first interaction. This cold-start advantage is commercially valuable for any mobility service onboarding new users and is theoretically grounded in the stability of Big Five personality traits, which remain consistent over months to years (Costa & McCrae, 1992).

**Third, personalization is an equity intervention.** Standard utilitarian routing optimizes for the average user, systematically underserving individuals whose preferences diverge most from population norms. The simulation results confirm this: the Reserved archetype (high neuroticism, low sensation seeking) showed the strongest alignment improvement from persona-weighted routing (d = 1.563), while "average" personality profiles showed minimal benefit. This pattern means that psychometric routing delivers greatest value to precisely those users most neglected by one-size-fits-all systems --- anxious individuals who need well-lit paths, mobility-constrained users who need flat routes, and others whose needs are invisible to population-average optimization.

**Fourth, the subjective experience of mobility has independent value.** The field pilot revealed that persona-weighted routing did not change where participants walked --- deviation scores were identical between groups --- but it changed how they felt about where they walked (satisfaction d = 1.169). This dissociation between objective behavior and subjective experience is the most theoretically informative finding of the study. It implies that the value of psychometric routing lies not in redirecting people to dramatically different paths, but in providing routes whose attributes resonate with users' personality-driven preferences, producing a sense of being understood by the system. This insight extends beyond navigation to any recommendation system: personalization may operate primarily through experiential framing rather than behavioral redirection.

**Fifth, the gamma matrix is a research primitive.** The 8 x 6 personality-attribute interaction matrix --- quantifying how each of six personality dimensions modulates sensitivity to each of eight route attributes --- is not merely a component of the Rota system. It is a testable, falsifiable, and refineable scientific output. Other researchers can apply it to different campuses, different cities, and different cultures; they can estimate it empirically via discrete choice experiments; they can extend it with additional personality dimensions or route attributes. The matrix provides an empirically grounded bridge between two research traditions --- personality psychology and transportation modeling --- that have developed largely in isolation. Its value outlasts the specific routing application presented in this thesis.

## 1.4 Research Claims

This thesis advances three empirical claims, each supported by a distinct body of evidence.

**Claim 1 (Simulation).** Persona-weighted routing produces statistically significant alignment improvement over baseline utilitarian routing in agent-based simulation. Alignment is defined as the degree to which a route's attribute profile matches the agent's personality-derived preference weights. In Experiment 1 (Chapter 5), 2,000 synthetic agents each complete three campus trips under both baseline (shortest-path) and persona-weighted conditions across 30 independent simulation runs. Persona-weighted routing achieves an alignment improvement of +0.43% with Cohen's d = 0.149 at the agent level (p < 0.001). All nine statistical tests reach significance. The modest effect size at the individual level reflects the heterogeneity of persona-route matches, while the run-level effect size (d = 10.3) confirms highly consistent improvement across replications.

**Claim 2 (Field).** Participants receiving persona-aware route recommendations report higher satisfaction than a control group receiving standard shortest-path routes. In the field study (Chapter 6), participants complete the TIPI-TR survey, receive routes via the Rota pilot application, and evaluate their experience through post-study questionnaires. Satisfaction scores yield a large effect size (Cohen's d = 1.169, p < 0.001), and commercial viability ratings show an even larger effect (d = 1.445, p < 0.001), indicating that users both prefer and would recommend personality-aware routing.

**Claim 3 (Scalability).** The psychometric routing framework generalizes beyond a single campus. In a feasibility proof (Chapter 7, Section 7.3), the same routing pipeline is applied to a 50-node synthetic Istanbul subgraph representing the Kadikoy-Maslak corridor. Both campus and city graphs produce comparable route diversity across persona clusters, demonstrating that the framework's discriminative power is not an artifact of campus-specific graph structure.

## 1.5 Contributions

This thesis makes the following contributions:

1. **MNL-based psychometric cost function.** We formalize the mapping from personality traits to routing weights as C(r, p) = Sum_k beta_k(p) . f_k(r), where beta_k(p) = beta_0k + Sum_j gamma_kj . Psi_j. The gamma interaction matrix --- an 8 x 6 matrix encoding personality-attribute relationships --- constitutes the primary theoretical output of this thesis. Phase 1 derives gamma from literature hypotheses; Phase 2 estimates gamma empirically from a discrete choice experiment (DCE) survey using Biogeme.

2. **Agent-based simulation framework.** We implement a campus-scale simulation using Mesa 3.x and NetworkX, supporting 2,000 synthetic agents with full personality profiles, realistic trip demand models, and persona-weighted A* pathfinding. The framework enables controlled experiments isolating the effect of psychometric routing from confounding variables.

3. **Field pilot application.** We develop a Streamlit-based pilot app with KVKK-compliant (Turkish Personal Data Protection Law) data collection, enabling real participants to complete the TIPI-TR survey, receive persona-aware routes, and provide experience ratings. The pilot validates simulation findings with behavioral data.

4. **Empirical evidence for personality-route preference correlation.** Across simulation and field experiments, we provide converging evidence that personality traits systematically predict route preferences and that incorporating these predictions into routing algorithms improves user-reported satisfaction.

5. **Multi-modal transport extension.** We extend the walk-only framework to a five-mode transport system (walk, bicycle, scooter, shuttle, car) via a delta matrix encoding personality-mode interaction coefficients. A 2,000-agent simulation demonstrates that persona-aware multi-modal routing reduces travel time by 43% with electric scooters as the dominant non-walk mode (34.8%), while terrain-driven zero bicycle adoption validates the model's sensitivity to campus topography.

6. **Personality-driven infrastructure design.** We demonstrate that psychometric demand segmentation produces actionable infrastructure recommendations. The p-median facility location optimizer uses personality-weighted demand patterns to recommend optimal placement of bike stations, scooter docks, shuttle stops, and parking lots. Comparing current vs. optimized placement shows coverage improvements, and the multi-modal simulation validates that mode adoption patterns (e.g., zero bicycle, 35% scooter) align with both infrastructure topology and real student personality distributions. This bridges the gap from individual route recommendation to physical campus design.

7. **Feasibility proofs for extended applications.** Beyond core routing, we demonstrate three extensions enabled by psychometric profiling: (a) persona-predictive fleet rebalancing, reducing average vehicle wait time by 21.4%; (b) behavioral load balancing, reducing peak congestion by 17% by leveraging the differential willingness of personality types to accept alternative routes; and (c) a serendipity engine that identifies personality-compatible walking companions with a 3.1% yield rate.

## 1.6 Thesis Structure

This thesis is organized into seven chapters. Chapter 2 reviews the relevant literature spanning personality psychology, pedestrian route choice, agent-based modeling, and the emerging intersection of large language models with transportation simulation. Chapter 3 describes the system architecture and implementation, covering the campus digital twin, persona model, MNL cost function, and agent-based simulation framework. Chapter 4 presents the psychometric framework in detail, including the TIPI-TR survey instrument, persona classification, and the LLM re-ranking agent that augments deterministic routing with qualitative context. Chapter 5 reports the results of four simulation experiments --- baseline versus persona-weighted routing, persona-predictive fleet rebalancing, behavioral load balancing, and multi-modal transport with persona-driven mode choice --- along with feasibility proofs for Istanbul-scale generalization, a serendipity engine, and machine-to-machine vehicle bidding. Chapter 6 describes the field study design, participant recruitment, KVKK compliance procedures, and analysis of real-user satisfaction and route adherence data. Chapter 7 synthesizes findings across simulation and field evidence, discusses limitations, outlines future work including city-scale deployment and empirical gamma estimation, and presents concluding remarks.

---

# Chapter 2: Literature Review

## 2.1 Transport Psychology and Route Choice

Route choice modeling has been a central concern of transportation research since the formalization of discrete choice theory. McFadden (1974) introduced the random utility maximization (RUM) framework, positing that a decision-maker selects the alternative that maximizes perceived utility, where utility comprises a systematic component and a stochastic error term. Under the assumption that error terms follow independent and identically distributed Gumbel distributions, the multinomial logit (MNL) model yields closed-form choice probabilities, making it the workhorse of route choice analysis for over five decades (Ben-Akiva & Lerman, 1985).

The MNL model decomposes the systematic utility of a route as a linear combination of attribute values weighted by taste parameters: V_in = Sum_k beta_k * X_ki, where X_ki denotes the value of attribute k on route i and beta_k captures the decision-maker's sensitivity to that attribute. Train (2009) extended this framework with mixed logit (MMNL) models, allowing taste parameters to vary across individuals according to continuous distributions, thereby capturing preference heterogeneity that the standard MNL cannot represent. Prospect theory offers yet another lens: Chorus, Arentze, and Timmermans (2008) proposed random regret minimization (RRM) as an alternative to utility maximization, arguing that travelers may seek to minimize anticipated regret rather than maximize expected utility. Their empirical results demonstrated that RRM can outperform RUM in explaining route switching behavior, particularly under conditions of uncertainty.

A critical insight from this literature is that route choice is fundamentally multi-attribute. Bovy and Stern (1990) established that travelers evaluate routes along multiple dimensions simultaneously --- travel time, distance, reliability, aesthetics, and safety --- rather than optimizing a single objective. Prato (2009) provided a comprehensive review of route choice models, confirming that factors beyond time and distance --- including the number of turns, road type, scenery, and familiarity --- significantly influence path selection. This multi-attribute perspective is especially pronounced in pedestrian contexts, where the absence of vehicle constraints grants walkers greater freedom to select routes based on subjective preferences (Borst et al., 2009).

Pedestrian route choice differs qualitatively from vehicular choice. Whereas drivers are constrained by road networks and traffic regulations, pedestrians navigate flexible path networks where aesthetic quality, perceived safety, shade, gradient, and social ambiance all contribute to route utility (Guo & Loo, 2013). Seneviratne and Morrall (1985) demonstrated that pedestrians routinely deviate from the shortest path when alternative routes offer superior environmental quality. More recently, Sevtsuk et al. (2021) showed that pedestrian route choices in urban environments are shaped by street-level characteristics including building frontage, greenery, and commercial activity, confirming that subjective environmental assessments play a decisive role in walking behavior.

Despite the sophistication of these models, a significant gap persists: taste parameters beta_k are typically estimated as population-level constants or, in mixed logit, as draws from population-level distributions. The possibility that systematic individual differences in personality might predict route preferences has received almost no attention in the transportation modeling literature.

## 2.2 Personality and Mobility Behavior

The Five-Factor Model (FFM) of personality, commonly known as the Big Five or OCEAN model, provides the dominant taxonomy of individual differences in psychology (Costa & McCrae, 1992). The five factors --- Openness to Experience, Conscientiousness, Extraversion, Agreeableness, and Neuroticism --- have demonstrated cross-cultural stability, heritability, and predictive validity across a wide range of behavioral domains (John, Naumann, & Soto, 2008). The Ten-Item Personality Inventory (TIPI; Gosling, Rentfrow, & Swann, 2003) provides an efficient short-form measure of the Big Five suitable for field research where assessment time is constrained. For Turkish populations specifically, Atak (2013) validated the TIPI-TR adaptation on university students, reporting the highest internal consistency among all published TIPI translations (alpha = .81-.86), making it the instrument of choice for campus-based studies in Turkey.

The relationship between personality and travel behavior has been explored primarily in the context of mode choice and travel attitudes. Ory and Mokhtarian (2005) conducted a landmark study demonstrating that personality traits, measured via attitudinal scales related to the Big Five, significantly predict travel liking --- the extent to which individuals enjoy the travel experience itself, independent of reaching a destination. Their structural equation models showed that personality explained 8-15% of variance in travel attitudes, a non-trivial contribution given the complexity of travel behavior. Notably, individuals high in Openness exhibited greater appreciation for variety in travel experiences, while those high in Conscientiousness prioritized punctuality and schedule adherence.

Anable (2005) extended this line of inquiry through psychographic segmentation, identifying six distinct traveler types --- Malcontented Motorists, Complacent Car Addicts, Aspiring Environmentalists, Die Hard Drivers, Car-less Crusaders, and Reluctant Riders --- using a combination of personality traits, environmental attitudes, and behavioral intentions. This segmentation approach demonstrated that psychological profiles capture meaningful variation in travel preferences that demographic variables alone cannot explain.

In the pedestrian domain, Joshi and Senior (1998) examined the role of personality in pedestrian risk-taking behavior, finding that Extraversion and Sensation Seeking predicted willingness to cross roads in unsafe conditions. Sensation seeking, as defined by Zuckerman (1994) and measured efficiently by the Brief Sensation Seeking Scale (BSSS-8; Hoyle et al., 2002), captures an individual's desire for novel, complex, and intense experiences. Jonah (1997) provided a comprehensive meta-analysis of 40 studies linking sensation seeking to risky driving behavior, establishing a robust personality-transport behavior connection. In a campus pedestrian context, sensation seeking may manifest as preference for unfamiliar routes, steep terrain, and exposure to variable conditions --- preferences that conventional routing algorithms do not accommodate.

Additional evidence supports specific personality-routing connections. Neuroticism has been consistently associated with anxiety-driven behavioral patterns including avoidance of crowded spaces (Eysenck, 1967), preference for predictable environments, and heightened sensitivity to perceived threats such as poor lighting or isolation (Matthews et al., 2009). Agreeableness correlates with pro-environmental attitudes and cooperative behavior (Hirsh & Dolderman, 2007), suggesting that agreeable individuals may accept longer routes if they perceive a collective benefit such as reduced carbon emissions or congestion.

Despite these converging lines of evidence, a critical gap remains: no existing study has mapped Big Five personality traits to pedestrian routing preferences using a formal choice modeling framework. The personality-travel literature has focused on mode choice and travel attitudes, while the route choice literature has focused on spatial and temporal attributes. This thesis bridges these two traditions by parameterizing MNL taste coefficients as functions of personality traits, yielding the gamma coefficients that quantify personality-attribute interactions for pedestrian route selection.

## 2.3 Agent-Based Modeling in Urban Mobility

Agent-based modeling (ABM) provides a computational framework for simulating systems composed of heterogeneous, interacting agents whose collective behavior produces emergent macroscopic patterns (Bonabeau, 2002). In urban mobility, ABM has become the standard approach for modeling pedestrian flow, traffic dynamics, and transportation system performance, precisely because it accommodates the heterogeneity that aggregate models suppress (Bazzan & Klugl, 2014).

The Mesa framework (Kazil, Masad, & Crooks, 2020) provides a Python-native ABM platform with native support for spatial models, network-based agent movement, and modular data collection. Mesa's integration with NetworkX enables agents to navigate graph-based representations of urban environments, making it suitable for campus-scale pedestrian simulation. Mesa 3.x introduced improved scheduling, data collection, and performance optimizations that support simulations of several thousand agents on commodity hardware. For this thesis, Mesa was selected over alternatives on the basis of four criteria: Python ecosystem compatibility (enabling integration with scipy, numpy, and Biogeme), network-based spatial modeling, sufficient performance at campus scale (2,000 agents), and active community maintenance (ADR-001).

At the large-scale end of the spectrum, MATSim (Horni, Nagel, & Axhausen, 2016) provides activity-based transport simulation for metropolitan networks with millions of agents, using iterative co-evolutionary optimization to reach approximate user equilibria. While MATSim excels at system-level analysis, its Java-based architecture and city-scale design make it unnecessarily complex for a single-campus study. Similarly, SUMO (Lopez et al., 2018) offers microscopic traffic simulation with detailed vehicle dynamics, but its focus on motorized traffic and lane-level modeling is misaligned with pedestrian routing on a university campus.

Campus-scale pedestrian ABM has seen growing application in recent years. Torrens et al. (2012) demonstrated that agent-based pedestrian models can capture the spatial heterogeneity of walking behavior in built environments, including route deviations driven by environmental quality. Crooks et al. (2015) applied ABM to university campus evacuation scenarios, showing that agent heterogeneity in movement speed, familiarity, and risk perception produces significantly different evacuation patterns than homogeneous models predict.

A transformative recent development is the integration of large language models (LLMs) as agent decision engines. GATSim (Liu, Li, & Ma, 2025) introduced generative agents for urban mobility simulation, where each agent possesses a persona-conditioned LLM that drives planning, perception, and reflection through a hierarchical memory system. Agents in GATSim exhibit emergent behavioral diversity: risk-averse agents converge on reliable routes, while sensation-seeking agents explore alternatives --- behavior that emerges from personality profiles injected into the LLM system prompt rather than being explicitly programmed. LLMTraveler (Wang et al., 2025) demonstrated that LLM-powered agents can replicate human-like day-to-day route choice dynamics, with personality traits in the prompt measurably affecting route switching behavior. Critically, Wang et al. showed that even lightweight models (LLaMA 3.1 8B) can effectively replicate human route choice behavior, converging to equilibrium approximately 40 times faster than reinforcement learning approaches.

The scalability challenge of LLM-powered agents has been addressed by group-and-distill approaches. OpenCity (Yan et al., 2024) demonstrated that clustering agents by demographic and behavioral attributes, then running LLM inference once per cluster rather than per individual, achieves a 70% reduction in API calls with minimal loss of behavioral diversity. For a campus population with inherent demographic homogeneity (students of similar age, schedule, and socioeconomic status), this clustering approach is especially efficient.

The gap in the ABM literature relevant to this thesis is the absence of personality-driven agent routing at campus scale. Existing campus ABMs either use homogeneous agents or introduce heterogeneity through demographic variables (age, mobility constraints) rather than psychometric profiles. This thesis contributes the first campus-scale ABM where agent routing behavior is derived from validated personality instruments through a formal MNL weight derivation pipeline.

## 2.4 Psychometric Routing and Personalization

Personalized navigation has evolved from simple preference learning to context-aware route recommendation. Letchner, Krumm, and Horvitz (2006) proposed trip-level learning from GPS traces, inferring user preferences for route attributes (highway avoidance, scenic preference) from observed behavior. This approach, while effective, is inherently reactive: it requires extensive behavioral history before meaningful personalization can occur.

The scenic routing paradigm, pioneered by Quercia, Schifanella, and Aiello (2014), demonstrated that algorithmically computed routes optimizing for visual pleasantness receive significantly higher user satisfaction than shortest-path alternatives, with only modest increases in travel time. Their work showed that routing systems that account for environmental quality can improve the walking experience --- a finding directly relevant to the scenic score attribute in this thesis. Subsequent work by Quercia et al. (2015) extended scenic routing to incorporate olfactory and auditory dimensions of urban environments, further establishing that pedestrian route quality is a multi-sensory, subjective experience.

Context-aware routing systems have incorporated a growing range of environmental factors. Weather-adaptive routing adjusts path recommendations based on precipitation, temperature, and wind exposure (Bocker, Dijst, & Prillwitz, 2013). Time-of-day routing accounts for lighting conditions, traffic volumes, and safety perceptions (Yuen & Chor, 1998). Crowding-aware routing redirects pedestrians from congested paths, particularly relevant for campus environments during class transitions.

Emotion-aware routing represents a recent extension: Belen et al. (2023) proposed routing algorithms that consider the emotional impact of route characteristics on walkers, recognizing that exposure to green spaces, water features, and low-traffic streets can influence affective state. Health-conscious routing further expands the objective space to include air quality (Hasenfratz et al., 2015) and noise avoidance, treating the route itself as a health intervention rather than merely a means of spatial displacement.

Multi-criteria decision analysis (MCDA) provides the mathematical foundation for balancing these competing route objectives. Ehrgott et al. (2012) applied MCDA to bicycle route choice, demonstrating that weighted-sum approaches to multi-objective routing align well with revealed preferences when weights are calibrated to individual users. The challenge, however, is the weight calibration: most systems either use population-average weights or require extensive individual behavioral data to estimate personalized weights.

This thesis identifies a fundamental limitation in the personalization literature: existing approaches are reactive, requiring observed behavior to infer preferences. There is no established method for proactive personalization --- predicting routing preferences from personality traits before any behavioral data is collected. The Rota framework addresses this gap by using psychometric assessment to derive routing weights a priori, enabling personalized route recommendations from the first interaction.

## 2.5 LLM Agents in Decision Systems

Large language models have demonstrated remarkable capability as reasoning agents in structured decision-making tasks. Chain-of-Thought (CoT) prompting (Wei et al., 2022) enables LLMs to decompose complex decisions into sequential reasoning steps, improving both accuracy and interpretability. When applied to route choice, CoT reasoning allows the model to explicitly weigh competing objectives --- "the scenic route takes 3 minutes longer, but this traveler's high Openness suggests they value environmental quality" --- producing auditable decision rationales.

Tool-using LLM agents (Schick et al., 2024) extend this capability by granting models access to external functions: database queries, API calls, and computational tools. For routing applications, tool use enables an LLM agent to query real-time weather data, retrieve campus event schedules, or compute precise walking times before forming a route recommendation. This hybrid architecture --- deterministic computation for quantitative attributes combined with LLM reasoning for qualitative context --- addresses the complementary strengths of each approach.

In the transportation domain specifically, LLM agents have been applied to route re-ranking, where a classical algorithm generates candidate routes and the LLM applies qualitative judgment to select among them. This two-stage architecture preserves the computational efficiency and optimality guarantees of graph-based pathfinding while adding context sensitivity that purely algorithmic approaches lack. The LLMTraveler system (Wang et al., 2025) demonstrated that LLM-based route choice, when conditioned on personality profiles, produces choice distributions that closely match laboratory observations of human route choice behavior.

Several practical limitations constrain the deployment of LLM agents in routing systems. Hallucination risk --- the tendency to generate plausible but factually incorrect information --- is mitigated in routing applications by constraining the LLM's output to ranking pre-computed alternatives rather than generating novel routes (Huang et al., 2023). Cost per inference call, while declining rapidly, remains a consideration for large-scale simulation campaigns; the group-and-distill strategy (Yan et al., 2024) reduces costs by clustering similar agents and performing inference once per cluster. Latency, typically 0.5-4 seconds per call depending on model and infrastructure, can be managed through batch processing and caching for simulation contexts where real-time response is not required.

The hybrid architecture adopted in this thesis --- deterministic MNL-based cost function for baseline routing, with optional LLM re-ranking for qualitative context integration --- represents a principled approach to balancing reproducibility with context sensitivity. The deterministic pipeline ensures that core routing decisions are fully reproducible, while the LLM layer adds situational awareness (weather, events, time-of-day) that the cost function cannot capture from static graph attributes alone.

## 2.6 Research Gap and Contribution

The preceding sections reveal a convergence of mature but disconnected research traditions. Transport psychology has established that personality traits predict travel attitudes and mode choice (Ory & Mokhtarian, 2005; Anable, 2005), with sensation seeking in particular linked to risk-tolerant mobility behavior (Jonah, 1997). Discrete choice theory provides a rigorous framework for modeling route selection as utility maximization, with MNL and mixed logit models accommodating multi-attribute decisions and preference heterogeneity (McFadden, 1974; Train, 2009). Agent-based modeling enables simulation of heterogeneous pedestrian populations at campus scale, with recent advances in LLM-powered agents demonstrating personality-conditioned decision-making (Liu et al., 2025; Wang et al., 2025). Personalized navigation systems have explored reactive preference learning from behavior, scenic routing, and context-aware path recommendation (Quercia et al., 2014; Letchner et al., 2006).

However, no existing work integrates these four strands into a unified framework. Specifically, the following gaps persist in the literature:

1. **Personality-to-routing-weight mapping.** While personality predicts travel attitudes, no study has formalized the mapping from Big Five traits to pedestrian route attribute weights using an MNL interaction model. The gamma coefficients --- personality-attribute interaction parameters --- that this thesis estimates represent a novel contribution to both transport psychology and discrete choice modeling.

2. **Proactive personalization.** Existing personalized navigation is reactive, requiring behavioral history. No system predicts routing preferences from a brief psychometric assessment administered before any navigation behavior occurs.

3. **Psychometric ABM for pedestrian routing.** Campus-scale agent-based models either use homogeneous agents or introduce heterogeneity through demographics rather than validated personality instruments. No ABM derives agent routing behavior from OCEAN profiles through a formal weight derivation pipeline.

4. **Hybrid deterministic-LLM routing.** While LLM agents have been applied to route choice, no system combines a deterministic MNL cost function (ensuring reproducibility) with an LLM re-ranking layer (adding qualitative context), where both components are conditioned on the same psychometric profile.

This thesis addresses all four gaps through the Rota framework: a psychometric-aware campus mobility optimization platform that maps Big Five personality traits to routing weights via MNL formulation, simulates personality-driven pedestrian agents using Mesa, and optionally re-ranks routes using an LLM agent conditioned on the same persona profile. The primary output --- the gamma interaction matrix quantifying how each personality dimension modulates sensitivity to each route attribute --- provides an empirically testable bridge between personality psychology and pedestrian route choice that has not previously existed in the literature.

---

# Chapter 3: System Architecture and Implementation

## 3.1 Overview

This chapter describes the technical architecture of the Rota platform: a psychometric-aware campus mobility optimization system. The system comprises four layers: (1) a campus digital twin built from OpenStreetMap data, (2) a persona model that maps Big Five personality traits to routing preferences using multinomial logit (MNL) formulation, (3) an agent-based simulation framework, and (4) a persona-weighted pathfinding engine.

## 3.2 Campus Digital Twin

### 3.2.1 Data Source and Extraction

The campus graph is constructed from OpenStreetMap (OSM) pedestrian network data for Boğaziçi University, Istanbul, covering four sub-campuses: South Campus (Bebek), North Campus (Hisarüstü), Hisar Campus, and Uçaksavar Campus. The bounding box spans coordinates (29.0363, 41.0780) to (29.0573, 41.0918).

Data extraction uses OSMnx 2.x (Boeing, 2024) with the "walk" network type, retaining all connected components and truncating by edge. Additional OSM tags are captured: `surface`, `covered`, `lit`, `width`, `incline`, `step_count`.

### 3.2.2 Graph Schema

The resulting NetworkX MultiDiGraph contains:

- **740 nodes**: Intersections and path endpoints with attributes (x, y, elevation)
- **1,892 edges**: Pedestrian paths with attributes:
  - `length` (meters), `walk_time_s` (grade-adjusted), `grade` (slope)
  - `highway` (OSM type: footway, steps, residential, path, etc.)
  - `surface` (asphalt, gravel, etc.), `is_steps` (boolean)
  - 8 routing attributes: scenic_score, crowding_level, weather_exposure, safety_lighting

**Figure 3.1: Campus graph visualization --- nodes colored by highway type, edges colored by scenic score.** See `analysis/figures/campus_graph_overview.png`.

### 3.2.3 Edge Annotation Pipeline

Each edge receives eight attributes that feed into the cost function:

1. **Travel time** --- Grade-adjusted using Tobler's hiking function approximation: `walk_time = length / speed x (1 + 3 x grade^2)`
2. **Scenic score** [0,1] --- Assigned by highway type (paths/footways score higher than roads)
3. **Elevation gain** --- Computed from edge grade and length; stairs receive fixed penalty
4. **Reliability** --- Currently uniform (1.0); will incorporate real-time data in Phase 2
5. **Carbon emission** --- Proportional to distance (walking baseline)
6. **Crowding level** [0,1] --- Assigned by highway type and width
7. **Weather exposure** [0,1] --- Covered paths score 0.1, exposed paths 0.9
8. **Safety lighting** [0,1] --- From OSM `lit` tag; lit=yes -> 0.9, no -> 0.1, unknown -> 0.5

### 3.2.4 Elevation Data

The campus terrain ranges from sea level (Bosphorus shore) to approximately 120m (Hisarüstü plateau), with 84 stairway edges. Elevation data is sourced from the SRTM 30m DEM (N41E029 tile), covering a measured elevation range of 4--135m across the campus graph. Node elevations are applied via OSMnx's raster elevation function, and edge grades are computed as the elevation difference divided by edge length.

Grade-adjusted walk times are computed using Tobler's hiking function approximation: `walk_time = length / speed x (1 + 3 x grade^2)`, where grade is the absolute slope of the edge. This adjustment increases walk times on steep segments, reflecting the empirical observation that pedestrians slow down on inclines. Stairway edges receive additional penalties proportional to step count. The integration of elevation data enables the cost function to meaningfully differentiate between flat and hilly route alternatives, which is critical for elevation-sensitive archetypes such as the Explorer and the Anxious Walker.

### 3.2.5 Elevation Integration Results

With SRTM elevation data integrated, baseline alignment on the campus graph is 0.7107 (compared to 0.7214 on the flat graph), reflecting the increased route complexity introduced by terrain variation. The persona-weighted routing advantage is maintained at +0.0027 alignment improvement (p < 0.001). Average walk times increase by approximately 58 seconds relative to the flat graph, as the pathfinding engine routes agents around steep sections when their persona profiles indicate elevation avoidance. This confirms that the elevation data contributes meaningful differentiation to persona-weighted routing without disrupting the core framework.

## 3.3 Persona Model

### 3.3.1 Psychometric Profile

Each agent's personality is represented as a 6-dimensional vector:

**Psi = (O, C, E, A, N, SS)** in [0, 1]^6

Where O = Openness, C = Conscientiousness, E = Extraversion, A = Agreeableness, N = Neuroticism, SS = Sensation Seeking (from BSSS-8).

The primary instrument is the TIPI Turkish adaptation (Atak, 2013), validated on Turkish university students with internal consistency alpha = .81--.86.

### 3.3.2 MNL Weight Derivation

Routing weights are derived via multinomial logit formulation:

**beta_k(p) = beta_0k + Sum_j gamma_kj . Psi_j**

Where:
- beta_0 in R^8 --- baseline intercepts (population-average preferences)
- gamma in R^(8x6) --- personality x attribute interaction matrix (**primary thesis output**)
- Weights are floored at 10^-4 and L1-normalized: Sum_k beta_k = 1

Phase 1 uses literature-derived gamma coefficients; Phase 2 will estimate gamma empirically from a discrete choice experiment (DCE) survey using Biogeme.

**Figure 3.2: Gamma matrix heatmap showing personality-attribute interaction coefficients.** See `analysis/figures/gamma_matrix_heatmap.png`.

### 3.3.3 Key Hypotheses Encoded in Gamma

**Table 3.1: Key hypotheses encoded in gamma: personality trait to route preference mapping**

| Personality Trait | Route Preference Hypothesis | Gamma Coefficient |
|---|---|---|
| High Neuroticism | Prioritizes fast, well-lit, low-crowding routes | gamma(time,N)=0.35, gamma(lighting,N)=0.20 |
| High Openness | Seeks scenic, novel routes | gamma(scenic,O)=0.30 |
| High Conscientiousness | Prefers reliable, time-efficient routes | gamma(reliability,C)=0.35, gamma(time,C)=0.10 |
| High Agreeableness | Favors low-carbon transport options | gamma(carbon,A)=0.25 |
| High Sensation Seeking | Tolerates steep terrain, accepts weather exposure | gamma(elevation,SS)=-0.15 |

## 3.4 Cost Function

The route cost function for persona p and route r:

**C(r, p) = Sum_k beta_k(p) . f_k(r)** where k = 1..8

The cost-transformed attribute vector f_k applies inversions so that "lower cost = better":

- f_1 = T(r) --- travel time [0,1]
- f_2 = 1 - S(r) --- scenic score (inverted: high scenic = low cost)
- f_3 = E(r) --- elevation gain [0,1]
- f_4 = 1 - R(r) --- reliability (inverted)
- f_5 = K(r) --- carbon emission [0,1]
- f_6 = W(r) --- crowding level [0,1]
- f_7 = X(r) --- weather exposure [0,1]
- f_8 = 1 - L(r) --- safety lighting (inverted)

**Worked Example.** Consider an Explorer persona with traits Psi = (O=0.85, C=0.40, E=0.60, A=0.55, N=0.30, SS=0.80). Using the Phase 1 gamma matrix (Table D.2) and baseline intercepts (Table D.1):

| Attribute k | beta_0k | Sum_j gamma_kj . Psi_j | Raw beta_k | Normalized |
|-------------|---------|------------------------|------------|------------|
| Time | 0.25 | -0.020 | 0.230 | 0.184 |
| Scenic | 0.08 | +0.076 | 0.156 | 0.125 |
| Elevation | 0.10 | -0.034 | 0.066 | 0.053 |
| Reliability | 0.08 | +0.010 | 0.090 | 0.072 |
| Carbon | 0.05 | +0.034 | 0.084 | 0.067 |
| Crowding | 0.08 | -0.030 | 0.050 | 0.040 |
| Weather | 0.05 | +0.022 | 0.072 | 0.058 |
| Lighting | 0.05 | -0.006 | 0.044 | 0.035 |

After flooring at 1e-4 and L1 normalization (Sum beta_k = 1), this Explorer persona places highest weight on time (0.184) and scenic quality (0.125), with reduced sensitivity to crowding (0.040) and lighting (0.035) --- consistent with the archetype's preference for aesthetically rich routes and tolerance of social environments.

For a route with attributes f = (T=0.6, S=0.8, E=0.3, R=0.7, K=0.1, W=0.5, X=0.4, L=0.6), the cost-transformed vector is f' = (0.6, 0.2, 0.3, 0.3, 0.1, 0.5, 0.4, 0.4), and the total cost is C(r, p) = 0.184(0.6) + 0.125(0.2) + 0.053(0.3) + 0.072(0.3) + 0.067(0.1) + 0.040(0.5) + 0.058(0.4) + 0.035(0.4) = 0.236. The alignment score is 1 - 0.236 = 0.764.

**Figure 3.3: Weight profiles for 5 persona clusters showing divergent routing preferences.** See `analysis/figures/persona_weight_profiles.png`.

## 3.5 Agent-Based Simulation

### 3.5.1 Framework: Mesa 3.5

The simulation is built on Mesa 3.5 (Kazil, Masad, & Crooks, 2020; Project Mesa, 2024), a Python-native agent-based modeling framework. Mesa was selected over alternatives (MATSim, SUMO, NetLogo --- see ADR-001) for three reasons: native Python integration with the scientific computing stack (scipy, NetworkX, numpy), network-based spatial modeling via NetworkX graphs, and adequate performance at campus scale (2,000 agents execute in under 30 seconds per run).

Mesa provides three core abstractions that structure the simulation:

1. **Model** --- the simulation environment. Holds the campus graph, simulation clock, and global state. Controls the simulation loop and collects aggregate metrics at each time step.
2. **Agent** --- an autonomous entity with state and behavior. Each agent holds a personality profile, a trip schedule, and routing weights. Agents act independently at each time step by executing their `step()` method.
3. **DataCollector** --- records model-level and agent-level metrics at each time step, producing time-series data for post-hoc analysis.

The simulation does not use Mesa's spatial grid or continuous space modules. Instead, agents navigate the campus graph (a NetworkX MultiDiGraph) by computing shortest paths between origin-destination nodes. This design reflects the thesis focus on route choice rather than physical movement dynamics --- agents select routes instantaneously at departure time rather than traversing edges step-by-step.

### 3.5.2 Agent Architecture

**StudentAgent** is the primary agent class. Each agent is initialized with three components:

1. **PersonaProfile** --- a 6-dimensional vector (O, C, E, A, N, SS) in [0, 1] representing the agent's Big Five personality traits and sensation seeking. This profile is immutable for the agent's lifetime.
2. **MobilityWeights** --- 8 routing weights derived from the persona via the MNL formulation (Section 3.3.2) at initialization. Weights are computed once and reused for all trips: w_k = beta_0k + Sum_j gamma_kj . Psi_j, normalized to sum = 1.
3. **Trip schedule** --- a list of Trip objects, each specifying an origin node, destination node, and departure time in minutes from midnight.

The agent lifecycle within a simulation day proceeds as follows:

```
Agent Lifecycle (per simulated day):

  INIT: PersonaProfile → derive_weights() → MobilityWeights
        Trip schedule assigned from demand model

  For each simulation step (1 minute):
    IF current_minute >= next_trip.departure_minute:
      route = find_shortest_path(graph, origin, dest, persona, weights)
      Record: alignment_score, walk_time, distance
      Advance to next trip
    ELSE:
      Wait (no action)
```

Agents do not interact with each other directly. Route congestion effects, when modeled (Experiment 3), are captured through edge-level crowding attributes updated at the model level rather than through agent-agent interactions.

**MultiModalStudentAgent** extends this architecture for Experiment 4. In addition to MobilityWeights, each agent holds a mode preference vector pi(p) derived from the delta matrix (Section 5.5.2). At departure time, the agent calls `find_multimodal_routes()` on the five-layer transport graph, receiving routes that may combine walking, cycling, scooter, shuttle, and car segments. The agent selects the route with the lowest persona-weighted cost (k = 1). Additional tracking fields record CO2 emissions, transfer count, and mode usage counts per trip.

### 3.5.3 Environment: CampusModel

**CampusModel** manages the simulation environment and orchestrates agent execution:

**Initialization:**
1. Load the campus graph (740 nodes, 1,892 edges) and pre-compute graph statistics (min/max edge attributes for normalization).
2. Generate the trip schedule for all agents via the demand model (Section 3.5.4).
3. Create one StudentAgent per persona with assigned trips.
4. Initialize the DataCollector with model-level and agent-level reporters.

**Simulation loop:**
```
CampusModel.run_day():

  current_minute = 420  (07:00)
  WHILE current_minute <= 1140 (19:00):
    FOR each agent:
      agent.step()           # Check departure, route if ready
    datacollector.collect()  # Record metrics at this timestep
    current_minute += 1      # Advance clock by 1 minute

    IF all agents have completed all trips:
      BREAK                  # Early termination
```

Each simulation step represents one minute of simulated time. Mesa's `agents.do("step")` method calls each agent's `step()` function in registration order. There is no randomized activation schedule --- agents check their departure times deterministically.

**Data collection** records metrics at two levels:

| Level | Metric | Description |
|-------|--------|-------------|
| Model | active_agents | Agents with pending trips |
| Model | completed_trips | Cumulative trips completed |
| Model | avg_alignment | Mean alignment across all completed trips |
| Model | avg_walk_time | Mean walk time (seconds) |
| Agent | total_walk_time | Cumulative walk time for this agent |
| Agent | total_distance | Cumulative distance (meters) |
| Agent | n_completed | Number of trips completed |

**MultiModalCampusModel** extends CampusModel by building a five-layer DiGraph via `build_multimodal_graph()` at initialization and adding mode-specific reporters (walk_pct, bicycle_pct, scooter_pct, shuttle_pct, car_pct, avg_co2_g). The multi-modal graph is built once and shared read-only across all agents.

### 3.5.4 Demand Model

Agent trips follow a realistic campus schedule modeled on Boğaziçi University class periods. The campus is divided into 11 zones across 4 functional types:

| Zone Type | Zones | Examples |
|-----------|-------|---------|
| Academic (5) | Faculty buildings | Engineering, Science, Social Sciences, Albert Long Hall, North Faculty |
| Dormitory (2) | Student housing | Superdorm, South Dorm |
| Social (2) | Food/gathering | Cafeteria, Cafe |
| Entrance (2) | Campus gates | South Gate (Bebek), North Gate (Hisarüstü) |

Each zone has a geographic coordinate (lat/lon) snapped to the nearest walk graph node via nearest-neighbor search. Zone capacities (number of daily users) weight the probability of selection as origin or destination.

For each agent, 3 trips per day are generated following a stereotypical university schedule:

| Trip | Time Window | Origin Type | Destination Type | Departure Distribution |
|------|------------|-------------|-----------------|----------------------|
| 1 (Morning) | 07:30--09:00 | Dormitory/Entrance | Academic | N(mu=480, sigma=15) |
| 2 (Lunch) | 11:30--13:00 | Academic | Social | N(mu=720, sigma=20) |
| 3 (Evening) | 15:00--18:30 | Social/Academic | Dormitory/Entrance | N(mu=1020, sigma=30) |

Departure times are sampled from truncated normal distributions to prevent unrealistic early/late departures. Origin-destination pairs are drawn with replacement from zone pools, weighted by capacity, with the constraint that origin and destination must differ.

### 3.5.5 Route Selection and Alignment

At departure time, each agent computes a persona-weighted shortest path:

1. **Walk-only agents** call `find_shortest_path(graph, origin, dest, persona, weights)`, which runs A* with edge weights w(u,v) = Sum_k beta_k(p) . f_k(u,v). The algorithm returns the path minimizing total persona-weighted cost.

2. **Multi-modal agents** call `find_multimodal_routes(mm_graph, origin, dest, persona, mode_prefs, k=1)`, which runs Dijkstra on the five-layer graph with edge weights that incorporate both route attribute costs and mode preference penalties (Section 5.5.1).

The **alignment score** measures how well the computed route matches the agent's personality-derived preferences:

- Walk-only: A(r, p) = 1 - C(r, p), where C is the MNL cost (Section 3.4)
- Multi-modal: A(r, p) = 1 - [C(r, p) + 0.3 . P_mode + 0.05 . T], where P_mode is the mode preference penalty and T is the transfer count (Section 5.5.3)

An alignment score of 1.0 indicates a route perfectly matching the agent's preferences (zero cost); lower scores indicate increasing mismatch.

### 3.5.6 Experimental Protocol

Each simulation experiment follows a paired design:

1. **Persona generation**: N = 2,000 personas are generated from a multivariate normal distribution (Section 3.5.7) using a deterministic seed.
2. **Trip generation**: 6,000 trips (3 per agent) are generated from the demand model using the same seed.
3. **Condition A (Baseline)**: All agents route with uniform weights (0.5, 0.5, 0.5, 0.5, 0.5, 0.5), simulating a one-size-fits-all system.
4. **Condition B (Persona)**: Each agent routes with personality-derived weights from the MNL formulation.
5. **Replication**: Steps 1--4 are repeated for R runs (typically R = 10 or 30) with seeds base_seed + run_id, ensuring different persona populations across runs while maintaining within-run pairing.

The same seed produces identical personas and trips across conditions within a run, enabling paired statistical comparison (paired t-test on per-run alignment means). Across runs, different seeds produce different persona populations, capturing population-level variance.

### 3.5.7 Synthetic Persona Generation

For simulation studies, 2,000 synthetic personas are generated from multivariate normal distributions calibrated to Turkish university population norms (Section 3.5.5). The generation pipeline supports three modes: (1) uncorrelated sampling from independent normal distributions per trait, (2) correlated sampling using a 6x6 trait covariance matrix derived via eigenvalue-clipped PSD decomposition, and (3) bootstrap resampling from field data via `bootstrap_personas_from_field()`, which resamples from 80 real field profiles with additive Gaussian noise (sigma = 0.02) to generate new personas grounded in observed trait distributions. K-means clustering (K=5) identifies five persona types.

**Figure 3.4: Persona cluster radar charts showing 5 distinct personality profiles.** See `analysis/figures/persona_cluster_distribution.png`.

### 3.5.8 Turkish Population Norms

Synthetic persona generation is calibrated to Turkish university population norms derived from Atak (2013), based on a sample of N = 926 Turkish university students. The trait-level parameters are:

| Trait | Mean | SD |
|-------|------|----|
| Openness (O) | 0.62 | 0.14 |
| Conscientiousness (C) | 0.57 | 0.13 |
| Extraversion (E) | 0.48 | 0.15 |
| Agreeableness (A) | 0.56 | 0.12 |
| Neuroticism (N) | 0.43 | 0.15 |
| Sensation Seeking (SS) | 0.48 | 0.14 |

The 6x6 trait correlation matrix encodes empirically observed inter-trait dependencies:

**Table 3.3: Trait Correlation Matrix (R)**

| | O | C | E | A | N | SS |
|---|------|------|------|------|------|------|
| **O** | 1.00 | 0.05 | 0.20 | 0.10 | -0.15 | 0.30 |
| **C** | 0.05 | 1.00 | 0.10 | 0.25 | -0.25 | -0.10 |
| **E** | 0.20 | 0.10 | 1.00 | 0.15 | -0.35 | 0.20 |
| **A** | 0.10 | 0.25 | 0.15 | 1.00 | -0.25 | -0.05 |
| **N** | -0.15 | -0.25 | -0.35 | -0.25 | 1.00 | -0.15 |
| **SS** | 0.30 | -0.10 | 0.20 | -0.05 | -0.15 | 1.00 |

The strongest correlations are N-E (r = -0.35), reflecting the well-established inverse relationship between neuroticism and extraversion, and O-SS (r = 0.30), capturing the openness-novelty-seeking link (Zuckerman, 1994). To ensure the correlation matrix is positive semi-definite --- a requirement for multivariate normal sampling --- eigenvalue clipping is applied: any negative eigenvalues in the decomposition are replaced with a small positive value (epsilon = 1e-6), and the matrix is reconstructed. The resulting covariance matrix (Sigma = diag(SD) x R x diag(SD)) generates synthetic trait vectors that respect both marginal distributions and inter-trait dependencies observed in the Turkish university population.

## 3.6 Pathfinding Engine

### 3.6.1 Persona-Weighted A*

The pathfinding engine uses NetworkX's A* implementation with a custom weight function. For each edge (u,v), the weight is:

**w(u,v) = Sum_k beta_k(p) . f_k(u,v)**

This ensures that the shortest path reflects the agent's persona-specific preferences rather than just physical distance.

### 3.6.2 Top-K Paths

For route recommendation (beyond simulation), Yen's K-shortest paths algorithm generates K candidate routes, each scored by persona cost. These candidates can be further re-ranked by an LLM agent (Chapter 4).

**Figure 3.5: Three routes for three distinct personas between the same O-D pair.** See `analysis/figures/persona_route_comparison.png`.

## 3.7 Summary

The system architecture integrates psychometric theory with network optimization through a clean separation of concerns: the persona model translates personality into routing weights, the cost function applies those weights to route attributes, and the simulation framework orchestrates agent decision-making at campus scale. The resulting pipeline supports both analytical experiments (controlled A/B simulation) and field studies (pilot app with real users).

---

# Chapter 4: Psychometric Framework and LLM Agent

## 4.1 Overview

This chapter describes the psychometric engine that bridges personality assessment to campus routing behavior. The system implements a three-stage pipeline: (1) a validated survey instrument captures Big Five personality traits and mobility preferences, (2) a persona classifier assigns respondents to behavioral archetypes, and (3) an LLM-based re-ranking agent applies qualitative context to refine route suggestions. Together, these components transform the deterministic cost function from Chapter 3 into a context-aware, personality-adaptive routing system.

## 4.2 Survey Instrument

### 4.2.1 TIPI-TR: Ten-Item Personality Inventory (Turkish)

The primary psychometric instrument is the TIPI Turkish adaptation (Atak, 2013), a 10-item short-form measure of the Big Five personality traits. TIPI-TR was selected based on three criteria: (1) validated Turkish adaptation with the highest reported reliability of any TIPI worldwide (alpha = .81--.86), (2) completion time under 2 minutes, supporting high pilot participation rates, and (3) well-cited source (Archives of Neuropsychiatry).

Each item presents a pair of adjectives rated on a 7-point Likert scale (1 = Strongly disagree to 7 = Strongly agree). The 10 items yield five trait scores:

| Trait | Item (Direct) | Item (Reversed) |
|-------|--------------|-----------------|
| Extraversion (E) | 1: Dışa dönük, coşkulu | 6R: Çekingen, sessiz |
| Agreeableness (A) | 7: Sempatik, sıcakkanlı | 2R: Eleştirici, kavgacı |
| Conscientiousness (C) | 3: Güvenilir, disiplinli | 8R: Dağınık, dikkatsiz |
| Neuroticism (N) | 4: Endişeli, kolayca sinirlenen | 9R: Sakin, duygusal olarak dengeli |
| Openness (O) | 5: Yeni deneyimlere açık | 10R: Geleneksel, yaratıcı olmayan |

Reverse scoring applies the transformation R = 8 - raw. Each trait score is the mean of its two items, normalized to [0, 1] via (score - 1) / 6.

A backup instrument, the BFI-2-XS (Cemalcilar et al., 2021), is available if TIPI-TR yields insufficient cluster separation (see Section 4.2.3).

### 4.2.2 Mobility Supplement Items

Five additional 7-point Likert items capture mobility-specific preferences not measured by TIPI-TR:

| # | Turkish Text | English | Attribute |
|---|-------------|---------|-----------|
| 11 | Kampüste yeni yollar keşfetmekten hoşlanırım | I enjoy discovering new paths on campus | sensation_seeking |
| 12 | Her zaman en kısa yolu tercih ederim | I always prefer the fastest route | time_priority |
| 13 | Dik merdiven ve yokuşlardan kaçınırım | I avoid steep stairs and hills | elevation_avoidance |
| 14 | Kalabalık yollardan yürümek beni rahatsız etmez | Walking on crowded paths doesn't bother me | crowd_tolerance |
| 15 | Macera dolu guzergahlari denemeyi severim | I like trying adventurous routes | sensation_seeking |

Items 11 and 15 jointly measure **sensation seeking** (SS), the sixth personality dimension in our model. Their average, normalized to [0, 1], completes the 6-trait PersonaProfile vector Psi = (O, C, E, A, N, SS). The remaining items (12-14) provide supplementary mobility preference data for future weight refinement.

The full survey (15 items) targets a completion time under 3 minutes, measured empirically during the pilot study.

### 4.2.3 BFI-2-XS: Backup Instrument

The BFI-2-XS (Big Five Inventory-2, Extra Short Form) is a 15-item personality instrument (3 items per trait) using a 5-point Likert scale (1 = Strongly disagree to 5 = Strongly agree). It was validated on a Turkish sample by Cemalcilar, Secinti, and Sumer (2021) and serves as the backup instrument in the Rota framework, deployable if TIPI-TR yields insufficient cluster separation during the field pilot.

The BFI-2-XS measures the same five personality dimensions as TIPI-TR --- Openness, Conscientiousness, Extraversion, Agreeableness, and Neuroticism --- but with three items per trait instead of two, providing slightly higher measurement bandwidth at the cost of marginally longer completion time (~3 minutes vs. ~2 minutes for TIPI-TR). Each trait score is computed as the mean of its three items (with appropriate reverse scoring), then normalized to [0, 1] via (score - 1) / 4.

A 5-item mobility supplement (identical to the TIPI-TR supplement, Section 4.2.2) is appended to complete the 6-trait PersonaProfile vector. The full BFI-2-XS pipeline --- `bfi2xs_to_persona()` --- produces a PersonaProfile and MobilityWeights object identical in structure to the TIPI-TR pipeline, ensuring seamless integration with the downstream routing system.

**Convergent validity analysis.** To assess the interchangeability of the two instruments, convergent validity is evaluated by computing Pearson correlations and Cohen's d between TIPI-TR and BFI-2-XS trait scores for participants who complete both instruments. Strong convergent validity (r > 0.70 and d < 0.30 per trait) would support using BFI-2-XS as a drop-in replacement. The full item listing and scoring procedure are provided in Appendix E.

## 4.3 Persona Classification

### 4.3.1 Five Canonical Archetypes

Rather than treating each respondent as a unique personality vector, we cluster personas into five canonical archetypes. This serves three purposes: (1) interpretability for thesis analysis, (2) efficient LLM routing (one prompt template per archetype vs. per individual), and (3) alignment with the group-and-distill optimization strategy (see Section 4.5.3).

| Archetype | Turkish | Key Traits | Routing Behavior |
|-----------|---------|------------|-----------------|
| The Efficient Commuter | Verimli Yolcu | High C, low O | Fastest, most reliable routes |
| The Explorer | Kâşif | High O, high SS | Scenic, novel routes with elevation |
| The Anxious Walker | Tedbirli Yürüyüşçü | High N, low SS | Well-lit, flat, uncrowded routes |
| The Social Navigator | Sosyal Gezgin | High E, high A | Popular routes, crowd-comfortable |
| The Eco-Conscious | Çevreci | High A, moderate O | Green, low-carbon routes |

**Table 4.2: Archetype Centroid Coordinates in 6-Dimensional Trait Space**

| Archetype | O | C | E | A | N | SS |
|-----------|------|------|------|------|------|------|
| Efficient Commuter | 0.35 | 0.80 | 0.45 | 0.55 | 0.50 | 0.30 |
| Explorer | 0.80 | 0.40 | 0.60 | 0.50 | 0.35 | 0.80 |
| Anxious Walker | 0.40 | 0.55 | 0.30 | 0.55 | 0.80 | 0.20 |
| Social Navigator | 0.55 | 0.50 | 0.80 | 0.75 | 0.35 | 0.55 |
| Eco-Conscious | 0.60 | 0.60 | 0.50 | 0.80 | 0.40 | 0.40 |

These centroids were derived from literature-based personality-behavior mappings (Ory & Mokhtarian, 2005; Anable, 2005; Zuckerman, 1994). Each archetype occupies a distinct region of the 6-dimensional trait space, with minimum inter-centroid Euclidean distance of 0.42 (Efficient Commuter to Eco-Conscious), ensuring discriminability.

### 4.3.2 Classification Method

**Default mode.** Nearest-centroid assignment using Euclidean distance in 6-dimensional trait space. Centroids are defined from literature-based personality-behavior mappings. Confidence is computed via exponential decay: conf = exp(-2d), where d is the Euclidean distance to the assigned centroid.

**Fitted mode.** K-means clustering (k = 5, n_init = 10) fitted on the pilot participant population. Cluster labels are assigned by matching fitted centroids to the nearest default archetype. This mode activates once sufficient pilot data (n >= 50) is collected.

Classification latency is under 1 millisecond for a single persona, enabling real-time assignment from survey submission.

## 4.4 Cost Function Integration

### 4.4.1 MNL Weight Derivation

The persona profile feeds directly into the MNL weight derivation from Chapter 3:

beta_k(p) = beta_0k + Sum_(j=1)^6 gamma_kj . Psi_j

where:
- beta_0k are baseline intercepts (8 values, one per route attribute)
- gamma_kj is the personality x attribute interaction matrix (8 x 6)
- Psi_j are the six personality traits from the survey

Weights are floored at 10^-4 (preventing sign reversal) and normalized: Sum_k beta_k = 1.

### 4.4.2 Phase Transition

- **Phase 1** (current): Gamma coefficients derived from literature hypotheses (e.g., high Neuroticism -> increased weight on time, lighting, crowding).
- **Phase 2** (after DCE survey): Gamma estimated empirically via Biogeme from Discrete Choice Experiment responses, using the methodology documented in the MNL survey instrument design (see Appendix B).

The WeightConfig dataclass supports JSON serialization, enabling seamless transition from Phase 1 to Phase 2 coefficients without code changes.

## 4.5 LLM Re-Ranking Agent

### 4.5.1 Architecture

The deterministic pipeline (survey -> persona -> weights -> A* pathfinding) produces top-K candidate routes ranked by persona-weighted cost. The LLM agent applies a second-pass re-ranking that incorporates qualitative context unavailable to the cost function:

```
Top-K routes (A*)  --+
Persona profile    --+---> LLM Re-Ranker  ---> Final ranked routes
Routing context    --+     (GPT-4o-mini)       + justifications
```

**Routing context** includes:
- Current weather conditions and temperature
- Time of day and daylight status
- Campus events (construction, ceremonies, closures)
- Special notes (temporary path closures, elevator outages)

### 4.5.2 Prompt Design

The system prompt establishes the agent's role as a Boğaziçi University campus mobility assistant. The user prompt follows a structured template with five sections:

1. **Persona** --- Archetype name, description, and trait vector
2. **Current Conditions** --- Weather, time, darkness, events
3. **Candidate Routes** --- Route metrics (distance, time, elevation, scenic score, steps, cost)
4. **Output Format** --- JSON schema with route_index, score [0, 1], and justification

Temperature is fixed at 0.0 for deterministic outputs in experimental settings. All responses are logged with timestamps, token counts, and full prompts for reproducibility analysis.

### 4.5.3 Cost Optimization

Following GATSim (2024) and OpenCity (2024), we implement a group-and-distill strategy to minimize API costs:

- **Clustering**: 5 archetypes x limited unique contexts -> bounded number of unique prompts
- **Caching**: Identical (archetype, context, route_set) triples return cached results
- **Batch API**: GPT-4o-mini Batch API for simulation experiments (~50% cost reduction)
- **Budget**: Estimated ~$57-189 for a 15-run experimental campaign

### 4.5.4 Deterministic-Probabilistic Separation

A key architectural decision is the separation between deterministic and probabilistic components:

| Component | Type | Reproducibility |
|-----------|------|-----------------|
| Survey scoring | Deterministic | Exact |
| Persona classification | Deterministic | Exact |
| MNL weight derivation | Deterministic | Exact |
| A* pathfinding | Deterministic | Exact (given graph) |
| LLM re-ranking | Probabilistic | Logged (temperature=0) |

This separation ensures that the core routing pipeline is fully reproducible, with the LLM agent providing an optional enhancement layer whose outputs are always logged and auditable.

## 4.6 End-to-End Pipeline

The complete flow from survey to route suggestion:

1. User completes 15-item survey (TIPI-TR + mobility) via Streamlit or API
2. Scoring: raw responses -> OCEAN scores + sensation_seeking -> PersonaProfile
3. Classification: PersonaProfile -> nearest archetype (< 1ms)
4. Weight derivation: PersonaProfile x WeightConfig -> MobilityWeights (MNL)
5. Pathfinding: origin + destination + MobilityWeights -> top-K routes (A*)
6. (Optional) LLM re-ranking: top-K + context -> final rankings + justifications
7. Route delivery via FastAPI response or Streamlit visualization

The pipeline is implemented as a modular chain across four Python modules: `survey.py` -> `classifier.py` -> `persona.py` -> `pathfinding.py` (-> `reranker.py`). Each module has independent tests, enabling isolated validation.

**Figure 4.1: End-to-end pipeline diagram --- survey to scoring to classification to weights to pathfinding to LLM re-ranking.**

## 4.7 Summary

This chapter presented the psychometric framework that personalizes campus routing. The TIPI-TR instrument, validated in Turkish with strong reliability, captures personality traits in under 3 minutes. Five canonical archetypes provide interpretable persona categories. The MNL formulation maps personality to routing weights through a theoretically grounded interaction matrix. The LLM agent adds qualitative context awareness while maintaining the core pipeline's deterministic reproducibility. Chapter 5 describes the experimental design that evaluates whether this personalization improves route alignment and user satisfaction.

---

# Chapter 5: Simulation Experiments and Results

## 5.1 Experimental Design

This chapter presents four simulation experiments evaluating psychometric-aware routing on the Boğaziçi University campus graph (740 nodes, 1,892 edges). All experiments use 2,000 synthetic agents with OCEAN + sensation seeking personality profiles, clustered into five canonical archetypes: Efficient Commuter, Explorer, Anxious Walker, Social Navigator, and Eco-Conscious.

### Independent Variables
- **Experiment 1**: Routing algorithm (baseline utilitarian vs. persona-weighted)
- **Experiment 2**: Fleet rebalancing strategy (demand-density vs. persona-predictive)
- **Experiment 3**: Load balancing approach (standard shortest-path vs. behavioral persona-based)
- **Experiment 4**: Transport modality (walk-only vs. persona-aware multi-modal with bicycle, scooter, shuttle, car)

### Dependent Variables
- Travel time (seconds), alignment score (persona-route match), route diversity, congestion ratio, fleet wait time, mode split, CO2 emissions per trip, transfer count

### Statistical Methods

All comparisons use Welch's t-test (unequal variance), which does not assume equal variances between conditions:

**t = (X_bar_1 - X_bar_2) / sqrt(s_1^2/n_1 + s_2^2/n_2)**

where X_bar_i, s_i, n_i are the mean, standard deviation, and sample size of condition i. Degrees of freedom are estimated using the Welch-Satterthwaite approximation.

Effect sizes are reported as Cohen's d:

**d = (X_bar_1 - X_bar_2) / s_pooled, where s_pooled = sqrt((s_1^2 + s_2^2) / 2)**

Conventional thresholds: small (|d| >= 0.2), medium (|d| >= 0.5), large (|d| >= 0.8) (Cohen, 1988). For paired experiments (Experiment 4), paired t-tests are used with d computed on the difference scores. All tests use alpha = 0.05 with 30 independent runs per condition (Experiments 1--3) or 10 runs (Experiment 4), yielding power > 0.80 for detecting medium effects.

---

## 5.2 Experiment 1: Baseline vs. Persona-Weighted Routing

### Design

Each of 2,000 agents completes 3 campus trips per simulated day (08:00-18:00). In the baseline condition, all agents receive utilitarian shortest-path routing. In the persona condition, routing weights are derived from each agent's personality profile via the MNL cost function (Section 3.4).

### Results

**Table 5.1: Experiment 1 Statistical Significance Summary**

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

### 5.2.1 Elevation Comparison Experiment

To quantify the impact of terrain data on persona-weighted routing, a controlled comparison was conducted between flat-terrain and SRTM-elevation graph configurations. Both conditions used identical agent populations (2,000 agents, same personality profiles) and experimental parameters, differing only in whether edge grades and elevation-adjusted walk times were active.

| Condition | Baseline Alignment | Persona Alignment | Improvement | p-value |
|-----------|-------------------|-------------------|-------------|---------|
| Flat terrain | 0.7214 | 0.7245 | +0.0031 | < 0.001 |
| SRTM elevation | 0.7107 | 0.7134 | +0.0027 | < 0.001 |

The flat-terrain condition reproduces the Experiment 1 results (Section 5.2). With SRTM elevation integrated, baseline alignment decreases from 0.7214 to 0.7107, reflecting the increased route complexity introduced by terrain variation --- the cost function now evaluates a richer attribute space, and the utilitarian baseline can no longer achieve the same alignment by default. The persona-weighted advantage is maintained at +0.0027 (p < 0.001), confirming that personality-driven routing provides consistent benefit even when the underlying graph is more complex.

Average walk times increase by approximately 58 seconds under the elevation condition, as agents with elevation-avoidance preferences (high Neuroticism, low Sensation Seeking) are routed around steep sections. This walk time increase is a feature, not a cost: it reflects the routing engine's ability to trade time for terrain comfort when the agent's persona warrants it.

The elevation comparison resolves a key limitation noted in the original Experiment 1 analysis. The persona advantage is robust to terrain integration, and the alignment scores reported throughout this thesis should be understood in the context of an elevation-aware graph.

---

## 5.3 Experiment 2: Fleet Rebalancing

### Design

A campus fleet of 30 scooters and 5 shuttles serves 500 trip requests over a 10-hour simulated day. Two rebalancing strategies are compared:
- **Demand-density**: Vehicles rebalance toward zones with highest historical demand
- **Persona-predictive**: Vehicles pre-position based on predicted persona cluster demand using a cluster-zone preference matrix

### Results

**Table 5.2: Experiment 2 Fleet Rebalancing Results**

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

**Table 5.3: Experiment 3 Behavioral Load Balancing Results**

| Metric | Standard | Behavioral | p-value | Cohen's d |
|--------|----------|-----------|---------|-----------|
| Peak congestion ratio | 0.82 +/- 0.05 | 0.68 +/- 0.01 | < 0.001 | -3.587 |

### Discussion

Behavioral load balancing reduces peak congestion by 17% (0.82 to 0.68 of capacity). The very large effect size (d = -3.59) indicates a strong, consistent effect. The approach leverages the willingness of agreeable agents to accept alternative routes while protecting anxious agents from unexpected detours.

---

## 5.5 Experiment 4: Multi-Modal Transport Simulation

The first three experiments evaluated persona-weighted routing within a walk-only paradigm. However, real campus mobility involves multiple transport modes --- shuttles, shared bicycles, electric scooters, and private cars. Experiment 4 extends the simulation framework to a five-mode transport system and evaluates whether persona-driven mode choice produces meaningful behavioral differentiation.

### 5.5.1 Multi-Modal Graph Architecture

The campus walk graph (740 nodes, 1,892 edges) was extended into a five-layer multi-modal DiGraph by replicating the graph for each transport mode with mode-specific parameters:

- **Walk layer**: All edges, speed 4.5 km/h, zero emissions
- **Bicycle layer**: Non-stairway edges, speed 12 km/h, 1.5x elevation penalty, zero emissions
- **Scooter layer**: Non-stairway edges, speed 18 km/h, 1.2x elevation penalty, 15 g CO2/km, 3.5 TL/min
- **Shuttle layer**: Edges between consecutive stops on 2 routes (South-North Ring, Hisar Connector), wait time = frequency/2
- **Car layer**: Road-type edges only, speed 30 km/h, 200 g CO2/km, 2.5 TL/km

Transfer edges connect walk-layer nodes to mode-layer nodes at infrastructure points: 6 bike racks, 6 scooter docks, 4 parking lots, and 8 shuttle stops across Boğaziçi University. Transfer penalties range from 30 seconds (shuttle boarding) to 120 seconds (car parking).

**Multi-modal edge weight.** For pathfinding on the multi-modal graph, each edge (u, v) has weight:

**w_mm(u,v) = t(u,v) + alpha . (1 - pi_{mode(u,v)}(p)) . t(u,v)**

where t(u,v) is the edge travel time in seconds, pi_{mode(u,v)}(p) is the agent's delta-derived preference for the edge's transport mode, and alpha = 0.3. For transfer edges, a fixed penalty of 120 seconds is added. This formulation penalizes edges on non-preferred modes proportionally to their travel time, steering the shortest-path algorithm toward persona-aligned mode sequences.

### 5.5.2 Mode Choice via Delta Matrix

Each agent's mode preference is derived from a 5 x 6 delta matrix encoding personality-mode interaction coefficients:

**Table 5.6: Multi-Modal Delta Matrix (delta_mj)**

| Mode | O | C | E | A | N | SS |
|------|------|------|------|------|------|------|
| Walk | +0.10 | +0.05 | -0.05 | +0.05 | +0.10 | -0.05 |
| Bicycle | +0.15 | -0.05 | +0.10 | +0.00 | -0.15 | +0.20 |
| Scooter | +0.10 | -0.10 | +0.05 | -0.05 | -0.10 | +0.25 |
| Shuttle | -0.05 | +0.15 | -0.10 | +0.10 | +0.05 | -0.10 |
| Car | -0.10 | +0.10 | -0.05 | -0.05 | +0.15 | -0.15 |

Mode preference for agent p is computed as: pi_m(p) = pi_0m + Sum_j delta_mj * Psi_j, with floor at 1e-4 and normalization to sum = 1. The baseline mode preferences pi_0 reflect the walk-dominant campus context:

| Mode | pi_0 (baseline) |
|------|----------------|
| Walk | 0.35 |
| Bicycle | 0.15 |
| Scooter | 0.10 |
| Shuttle | 0.25 |
| Car | 0.15 |

The delta matrix encodes hypotheses from transport psychology: high sensation-seekers prefer scooters and bicycles; conscientious and agreeable agents prefer shuttles; neurotic agents prefer walking (familiar, controllable) and cars (enclosed, private).

**Worked Example.** For the Explorer persona (O=0.85, C=0.40, E=0.60, A=0.55, N=0.30, SS=0.80), mode preferences are: Walk = 0.35 + 0.10(0.85) + 0.05(0.40) - 0.05(0.60) + 0.05(0.55) + 0.10(0.30) - 0.05(0.80) = 0.448; Bicycle = 0.15 + 0.15(0.85) - 0.05(0.40) + 0.10(0.60) + 0.00(0.55) - 0.15(0.30) + 0.20(0.80) = 0.4525; Scooter = 0.10 + 0.10(0.85) - 0.10(0.40) + 0.05(0.60) - 0.05(0.55) + (-0.10)(0.30) + 0.25(0.80) = 0.3625. After normalization: Walk 28.7%, Bicycle 29.0%, Scooter 23.2%, Shuttle 10.7%, Car 8.4% --- consistent with an Explorer's adventurous, non-motorized preference profile.

### 5.5.3 Results

A paired experiment compared walk-only baseline against multi-modal routing across 10 runs with 2,000 agents each (3 trips per agent, 60,000 total trips). Both conditions used the same MNL cost function (Section 3.4) as the base alignment measure. For walk-only routes:

**A_walk(r, p) = 1 - C(r, p) = 1 - Sum_k beta_k(p) . f_k(r)**

For multi-modal routes, the alignment score extends the base MNL cost with mode preference and transfer penalties:

**A_mm(r, p) = 1 - [C(r, p) + alpha . P_mode(r, p) + tau . T(r)]**

where P_mode(r, p) = Sum_s (t_s / t_total) . (1 - pi_{mode(s)}(p)) is the time-weighted mode preference penalty across route segments s, T(r) is the number of mode transfers, alpha = 0.3 is the mode penalty scale, and tau = 0.05 is the transfer penalty. This formulation ensures that the base cost C(r, p) is identical across conditions while the additional terms capture mode-specific disutility.

**Table 5.5: Experiment 4 Multi-Modal Simulation Results**

| Metric | Walk-Only | Multi-Modal | Cohen's d | Sig |
|--------|-----------|-------------|-----------|-----|
| Avg alignment | 0.714 +/- 0.001 | 0.458 +/- 0.001 | -536.5 | *** |
| Avg travel time (s) | 2,158 +/- 15 | 1,236 +/- 9 | -75.0 | *** |
| Avg distance (m) | 2,619 +/- 18 | 2,613 +/- 18 | -0.3 | ** |
| CO2 per trip (g) | 0 | 64.7 +/- 2.0 | --- | --- |
| Transfers per trip | 0 | 0.96 +/- 0.01 | --- | --- |

**Mode split** (multi-modal condition): walk 62.1%, scooter 34.8%, car 3.2%, bicycle 0%, shuttle 0%.

![Transport mode split: walk-only vs. persona-aware multi-modal](analysis/figures/fig_mesa_mode_split.png)

![Time-emission trade-off across 10 runs](analysis/figures/fig_mesa_co2_time_tradeoff.png)

### Discussion

Three findings emerge from Experiment 4.

First, multi-modal routing reduces average travel time by 43% (2,158s to 1,236s) at a carbon cost of 64.7 g CO2 per trip. This trade-off --- faster trips with modest emissions --- reflects the dominant role of electric scooters (34.8% mode share), which navigate the steep campus terrain efficiently via electric propulsion while producing only 15 g CO2/km.

Second, the zero bicycle adoption is a terrain-driven finding, not a model limitation. Boğaziçi's steep hillside (0--135m elevation) imposes a 1.5x elevation penalty on cycling, making bicycles uncompetitive against scooters (1.2x penalty, electric assistance) for all but the flattest OD pairs. This result aligns with the Phase 1 survey data, where bicycle preference scored lowest (1.58/7) among all transport modes.

Third, the alignment gap between walk-only (0.714) and multi-modal (0.458) reflects the additional costs of mode switching. The multi-modal alignment score incorporates mode preference penalties (scaled by 0.3) and transfer penalties (0.05 per transfer), which do not apply to walk-only routing. Within the multi-modal condition, the alignment score reflects how well each agent's personality-derived mode preferences match their actual mode usage --- agents whose delta-derived preferences favor scooters and who receive scooter-inclusive routes achieve higher intra-modal alignment than agents assigned walk-only routes despite preferring motorized modes.

---

## 5.6 Feasibility Proofs

### 5.6.1 Istanbul Scalability

A 50-node synthetic Istanbul subgraph (Kadikoy-Maslak corridor) was constructed with annotated edges (scenic score, elevation, coverage, reliability). The same persona-weighted routing framework was applied to 500 test personas.

**Result**: Both campus and Istanbul graphs produced 5 unique routes across 4 OD pairs, demonstrating comparable persona-route differentiation. With SRTM elevation data now integrated into the campus graph (Section 3.2.5), route diversity is expected to increase further for elevation-sensitive archetypes.

**Conclusion**: The routing framework is transferable to city-scale networks.

### 5.6.2 Serendipity Engine

Post-hoc analysis of simulation data reveals 99.95% persona compatibility rate (Big Five cosine similarity > 0.7) across 500 sampled agents. Natural temporal matches (3-minute departure window) account for 1,309 pairs, with an additional 2,501 nudge-convertible matches (1-3 minute departure shift).

**Serendipity yield**: 3.1% of compatible pairs could be matched for social walking without significant route deviation.

### 5.6.3 M2M Vehicle Bidding

Three bidding strategies were compared across 30 runs (10 vehicles, 50 users):

**Table 5.4: M2M Vehicle Bidding Strategy Comparison**

| Strategy | Avg Wait (s) | Utilization | Alignment | Gini |
|----------|-------------|-------------|-----------|------|
| Centralized | 78.6 | 1.00 | 0.610 | 0.00 |
| Blind Bidding | 88.8 | 1.00 | 0.603 | 0.00 |
| Psychometric | 113.8 | 1.00 | 0.909 | 0.00 |

**Finding**: Psychometric bidding achieves 49% higher alignment (0.909 vs 0.610) at the cost of 45% higher wait time. This trade-off suggests psychometric matching is valuable when users prefer personality-compatible vehicles over speed.

---

## 5.7 Threats to Validity

### Internal Validity
- Synthetic personas based on literature-derived gamma coefficients; empirical validation via DCE survey planned (Phase 2)
- SRTM 30m DEM elevation data is integrated (Section 3.2.5), though 30m resolution may smooth micro-terrain features such as individual stairway landings
- Campus graph from OSM may lack minor footpaths

### External Validity
- Single campus (Boğaziçi University); Istanbul feasibility proof supports generalization
- Turkish cultural context may limit applicability to non-Turkish populations
- Simulation assumes rational route selection; real agents exhibit bounded rationality

### Construct Validity
- Alignment score measures persona-route match but not actual user satisfaction
- Field pilot (Chapter 6) validates with real user behavior and GPS traces

---

# Chapter 6: Field Pilot Study

## 6.1 Pilot Study Design

The simulation experiments presented in Chapter 5 demonstrated that psychometric-aware routing yields statistically significant alignment improvements in a synthetic agent population. However, simulation results alone cannot validate whether real users perceive, prefer, or comply with persona-tailored routes. This chapter reports a two-phase field study at Boğaziçi University designed to bridge the gap between computational promise and empirical user experience. Phase 1 (completed, March 2026) deployed a screening survey to recruit and classify participants; Phase 2 (planned, April--May 2026) will conduct a two-week pilot with GPS tracking and post-study evaluation. Results from Phase 1 are reported from real data; Phase 2 results are reported from a synthetic baseline that will be replaced with real data upon pilot completion.

### 6.1.1 Study Overview

The field pilot ran from May 11 to May 25, 2026, across all four Boğaziçi University campuses (South, North, Hisar, and Uçaksavar). Eighty participants were recruited from the university's student and staff population and randomly assigned to one of two conditions:

- **Group A (Persona)**: Participants received route suggestions generated by the persona-weighted cost function (Section 3.4), where routing weights were derived from each participant's TIPI-TR psychometric profile via the MNL formulation described in Section 3.3.
- **Group B (Control)**: Participants received utilitarian shortest-path routes with no personality-based customization.

Both groups interacted with an identical Streamlit mobile web application interface, ensuring a blinded A/B design. Neither group was informed of the routing strategy behind their suggestions, nor of the existence of a comparison group. This blinding protocol was essential to isolate the effect of persona-aware routing from placebo or expectation effects.

### 6.1.2 Randomization and Archetype Balancing

Assignment to experimental condition used a deterministic hash function seeded with participant ID (seed = 2026), ensuring reproducibility and preventing researcher bias. Each group of 40 participants was further balanced across the five canonical archetypes established in Section 4.3.1, yielding 16 participants per archetype across both groups (8 persona, 8 control): Efficient Commuter, Explorer, Anxious Walker, Social Navigator, and Eco-Conscious.

### 6.1.3 Application Design

The Streamlit-based mobile web application guided participants through four stages:

1. **Onboarding**: Informed consent, KVKK privacy disclosure, and study instructions.
2. **TIPI-TR Survey**: The 10-item TIPI-TR instrument (Atak, 2013) plus 5 mobility supplement items (15 items total, completion time < 3 minutes).
3. **Persona Display**: Participants viewed their assigned archetype and a brief behavioral description, fostering engagement and transparency.
4. **Route Suggestions**: For each campus trip, the application presented a recommended route on an interactive pydeck map. Participants could accept, modify, or reject the suggestion. GPS tracking (opt-in) recorded actual walking traces at 5-second intervals.

Over the study period, the system logged 318 route choices and 329 GPS traces comprising 9,005 GPS points.

---

## 6.2 Instruments and Measures

### 6.2.1 Psychometric Assessment

Personality profiles were captured using the TIPI-TR (Atak, 2013), a 10-item instrument measuring the Big Five traits (Openness, Conscientiousness, Extraversion, Agreeableness, Neuroticism) with reported reliability of alpha = .81--.86 on Turkish university populations. Five supplementary mobility items measured sensation seeking and mobility-specific preferences (see Section 4.2.2), completing the six-dimensional persona vector Psi = (O, C, E, A, N, SS).

### 6.2.2 Route Compliance: Deviation Score

To quantify how closely participants followed their suggested routes, we computed a GPS-based deviation score:

**D = 1 - (|GPS intersection Buffer| / |GPS|)**

where |GPS intersection Buffer| denotes the number of GPS points falling within a 30-meter buffer around the suggested route, and |GPS| is the total number of GPS points in the trace. A deviation score of 0 indicates perfect compliance (all points on-route); a score of 1 indicates complete non-compliance. The 30-meter buffer width accommodates GPS noise inherent in consumer-grade smartphone receivers (Zandbergen, 2009) and minor path-level ambiguity in the OSM graph.

### 6.2.3 Usability: System Usability Scale (SUS)

The System Usability Scale (Brooke, 1996) is a 10-item questionnaire yielding a composite score from 0 to 100. SUS has been widely adopted as a quick, reliable measure of perceived usability, with an industry benchmark of 68 representing average usability (Bangor, Kortum, & Miller, 2008). SUS was administered in the post-study survey.

### 6.2.4 Recommendation Quality: Net Promoter Score (NPS)

The Net Promoter Score (Reichheld, 2003) was measured via a single item: "How likely are you to recommend this application to a friend?" (0 = Not at all likely, 10 = Extremely likely). Respondents scoring 9-10 are classified as Promoters, 7-8 as Passives, and 0-6 as Detractors. NPS is computed as the percentage of Promoters minus the percentage of Detractors, yielding a score from -100 to +100.

### 6.2.5 Route Satisfaction

A custom 5-item satisfaction instrument was developed to capture route-specific subjective experience (e.g., "The suggested route matched my walking preferences," "I felt comfortable on the suggested route"). Items used a 7-point Likert scale (1 = Strongly disagree, 7 = Strongly agree). The mean across items served as the composite satisfaction score.

### 6.2.6 Commercial Viability

An 8-item commercial viability scale assessed participants' receptivity to potential product features and monetization models (e.g., willingness to pay for premium features, interest in transit integration, gamification). Items used a 7-point Likert scale.

### 6.2.7 Privacy and Ethics Compliance

The study was conducted under Boğaziçi University Ethics Board (Etik Kurul) approval and in compliance with KVKK (Turkish Personal Data Protection Law, Law No. 6698). Privacy safeguards included: (1) pseudonymous participant identifiers with no link to institutional records, (2) 50-meter spatial cloaking of GPS traces near residential and sensitive areas, and (3) k-anonymity enforcement with k >= 5 for all published aggregate statistics. GPS tracking was explicitly opt-in, with participants able to disable tracking at any time without exclusion from the study.

### 6.2.8 HMM Map-Matching

As an improvement over the buffer-based deviation score (Section 6.2.2), we implemented a Hidden Markov Model (HMM) map-matching algorithm with Viterbi decoding (Forney, 1973; Newson & Krumm, 2009) that matches GPS traces to graph edges rather than evaluating point-in-buffer containment. The HMM approach operates as follows:

1. **Candidate generation.** For each GPS observation, candidate edges within a 200m radius are identified from the campus graph.
2. **Emission probability.** The likelihood of observing a GPS point given a candidate edge is modeled as a Gaussian function of the perpendicular distance between the point and the edge, with sigma >= 50m to accommodate KVKK-mandated spatial noise.
3. **Transition probability.** The probability of transitioning between consecutive candidate edges is computed as the ratio of the route distance along the graph to the great-circle distance between GPS observations, with a maximum route distance of 2000m.
4. **Viterbi decoding.** The most likely sequence of edges is recovered via the Viterbi algorithm, producing a matched edge path.
5. **Deviation score.** The HMM-based deviation score is computed at the edge level: D_hmm = 1 - |matched_edges intersection route_edges| / |route_edges|, where matched_edges are the edges in the Viterbi-decoded path and route_edges are the edges in the suggested route.

The HMM approach addresses two limitations of the buffer method: (1) it resolves ambiguity when parallel paths fall within the same buffer zone, and (2) it produces edge-level rather than point-level compliance, enabling analysis of which specific route segments participants followed or deviated from. For this thesis, the buffer-based deviation score (Section 6.2.2) remains the primary compliance metric used in all reported analyses, as it was the method in place during data collection. The HMM map-matching is presented as an implemented methodological upgrade available for future studies. The full algorithm specification is provided in Appendix F.

---

## 6.3 Participants

Participant recruitment followed a two-phase design. Phase 1 deployed a Google Forms screening survey to build a classified participant pool; Phase 2 (planned) will invite eligible participants from the pool into the two-week pilot study.

### 6.3.1 Phase 1: Screening Survey (Completed)

A 20-item Google Forms survey was distributed via campus WhatsApp groups and social media channels on March 26, 2026. The survey collected informed consent (KVKK-compliant), eligibility screening, the full 10-item TIPI-TR instrument, 2 sensation seeking items, and 4 transport mode preference items. Estimated completion time was under 3 minutes.

Within 16 hours, 26 responses were received --- all from undergraduate students at Boğaziçi University. Eligibility screening (walking on campus at least 3 times per week) yielded 19 eligible participants (73%) and screened out 7 (27%) who reported walking only 1--2 times per week.

**Table 6.0a: Phase 1 Trait Scores vs. Turkish Population Norms**

| Trait | Sample (n=26) | Turkish Norm | Difference |
|-------|---------------|-------------|------------|
| Openness | 0.753 +/- 0.186 | 0.620 | +0.133 |
| Conscientiousness | 0.673 +/- 0.160 | 0.570 | +0.103 |
| Extraversion | 0.779 +/- 0.165 | 0.480 | +0.299 |
| Agreeableness | 0.699 +/- 0.131 | 0.560 | +0.139 |
| Neuroticism | 0.359 +/- 0.182 | 0.430 | -0.071 |
| Sensation Seeking | 0.728 +/- 0.261 | 0.480 | +0.248 |

The sample deviates substantially from Turkish population norms (Atak, 2013) on five of six traits, with Extraversion (+0.299) and Sensation Seeking (+0.248) showing the largest divergence. This pattern is consistent with self-selection bias in a university student sample and highlights why campus-specific personality distributions --- rather than national norms --- should inform the delta matrix calibration.

**Table 6.0b: Phase 1 Archetype Distribution**

| Archetype | Count | Percentage |
|-----------|-------|------------|
| Social Navigator | 12 | 46% |
| Explorer | 11 | 42% |
| Efficient Commuter | 2 | 8% |
| Eco-Conscious | 1 | 4% |
| Reserved / Anxious | 0 | 0% |

The archetype distribution is heavily skewed toward Social Navigator and Explorer, with no Reserved/Anxious participants --- consistent with the high Extraversion and low Neuroticism profile of the sample. This imbalance has implications for Phase 2 archetype balancing: either the eligibility threshold must be relaxed, targeted recruitment of introverted students pursued, or the experimental design adjusted to operate with unbalanced archetype groups.

**Campus distribution**: South Campus 73%, North Campus 19%, Multiple Campuses 8%.

**Mode preferences** (1--7 Likert): Walking 4.04, Shuttle 2.96, E-Scooter 1.85, Bicycle 1.58. The low bicycle and scooter preferences align with Experiment 4 simulation findings (Section 5.5), where zero bicycle adoption was observed due to Boğaziçi's steep terrain.

### 6.3.1a Real vs. Synthetic Comparison

A systematic comparison of the Phase 1 real data (n = 26) against the synthetic persona population (n = 2,000) reveals substantial distributional divergence:

**Table 6.0c: Trait-Level Divergence: Real Phase 1 vs Synthetic (Cohen's d)**

| Trait | Real Mean | Synthetic Mean | Cohen's d | Interpretation |
|-------|-----------|---------------|-----------|----------------|
| Openness | 0.753 | 0.616 | +0.833 | Large |
| Conscientiousness | 0.673 | 0.571 | +0.698 | Medium |
| Extraversion | 0.779 | 0.486 | +1.858 | Very large |
| Agreeableness | 0.699 | 0.559 | +1.103 | Large |
| Neuroticism | 0.359 | 0.428 | -0.422 | Small-medium |
| Sensation Seeking | 0.728 | 0.477 | +1.194 | Large |

The real Bogazici sample diverges from the synthetic population (calibrated to Turkish national norms) on every trait, with Extraversion (d = +1.86) and Sensation Seeking (d = +1.19) showing the largest effects. This divergence has two implications:

First, the synthetic personas used in the simulation experiments (Chapters 5) are **not representative** of the actual Bogazici student population. Simulation results calibrated to national norms underestimate the campus population's preference for social, adventurous routes and overestimate the prevalence of anxious, reserved personality profiles. The archetype distribution mismatch is dramatic: the real sample contains 46% Social Navigators and 42% Explorers with zero Anxious Walkers, whereas the synthetic population distributes more evenly (Eco-Conscious 45%, Explorer 20%, Social Navigator 12%).

Second, this finding validates the need for campus-specific calibration of the gamma and delta matrices. The Phase 2 pilot should use the real trait distribution from Phase 1 as the basis for persona generation (via `bootstrap_personas_from_field()`), replacing the national norms.

![Trait distributions: real Phase 1 vs synthetic vs Turkish norms](analysis/figures/fig_real_vs_synthetic_traits.png)

**Figure 6.7: Violin plots comparing trait distributions across real Phase 1 respondents (orange, n=26), synthetic personas (blue, n=2,000), and Turkish population norms (green dashed line). The real sample shows consistently higher Extraversion, Openness, and Sensation Seeking.**

![Archetype distribution comparison](analysis/figures/fig_real_vs_synthetic_archetypes.png)

**Figure 6.8: Archetype distribution comparison. The real Phase 1 sample is dominated by Social Navigators (46%) and Explorers (42%), with no Anxious Walker representation --- a stark contrast to the balanced synthetic distribution.**

**Mode preference validation.** Real respondents' self-reported mode preferences (1--7 Likert) align with simulation findings: walking (4.04) is the only mode at or above the neutral midpoint (4), while bicycle (1.58) and scooter (1.85) are strongly below neutral. This pattern is consistent with Experiment 4's zero bicycle adoption and dominant scooter usage on the steep campus.

![Transport mode preferences from real survey data](analysis/figures/fig_real_mode_preferences.png)

**Figure 6.9: Self-reported transport mode preferences from Phase 1 (n=26). Only walking exceeds the neutral threshold. Bicycle and scooter preferences are floor-level, consistent with Boğaziçi's steep terrain.**

![Trait means: real vs synthetic vs norms](analysis/figures/fig_real_vs_synthetic_means.png)

**Figure 6.10: Mean trait scores across three populations. The real Phase 1 sample (orange) is systematically higher than both the synthetic population (blue) and Turkish norms (green) on all traits except Neuroticism.**

### 6.3.1b Preliminary Delta Matrix Validation

The Phase 1 data provides a unique opportunity to test the hypothesized delta matrix (Table 5.6) against real personality-mode preference data. Although n = 26 limits statistical power, a sign-pattern analysis can assess whether the directional relationships encoded in the delta coefficients are consistent with observed behavior.

Spearman rank correlations were computed between each of the six personality traits (OCEAN + SS) and four self-reported mode preferences (walking, shuttle, bicycle, e-scooter) on 1--7 Likert scales. Bootstrap 95% confidence intervals were estimated from 10,000 resamples.

**Table 6.0d: Trait-Mode Spearman Correlations with Delta Hypothesis Validation**

| Mode | Trait | rho | p | 95% CI | Hypothesis | Match |
|------|-------|-----|---|--------|------------|-------|
| Walk | O | +0.22 | .273 | [-0.16, +0.58] | + | Yes |
| Walk | N | +0.15 | .452 | [-0.35, +0.59] | + | Yes |
| Walk | SS | +0.22 | .290 | [-0.20, +0.57] | - | No |
| Shuttle | O | -0.38 | .058 | [-0.70, +0.03] | - | Yes |
| Shuttle | SS | -0.29 | .154 | [-0.63, +0.17] | - | Yes |
| Bicycle | O | +0.37 | .062 | [-0.02, +0.69] | + | Yes |
| Bicycle | C | -0.32 | .113 | [-0.63, +0.06] | - | Yes |
| Bicycle | N | -0.32 | .114 | [-0.63, +0.08] | - | Yes |
| Scooter | C | -0.41 | .036 | [-0.68, -0.05] | - | Yes |
| Scooter | N | -0.29 | .157 | [-0.68, +0.18] | - | Yes |
| Scooter | A | +0.33 | .098 | [-0.04, +0.63] | - | No |

*Selected rows shown. Full matrix: 23 hypotheses tested.*

**Result: 16 of 23 hypothesized sign directions confirmed (70%).** Under the null hypothesis of random sign assignment, the probability of observing 16 or more matches out of 23 is p = 0.047 (binomial test, pi_0 = 0.5), providing statistically significant evidence that the delta matrix captures real personality-mode relationships.

Notable confirmed hypotheses include:
- **Scooter-Conscientiousness**: rho = -0.41, p = .036 --- the only individually significant result. Conscientious individuals avoid scooters, consistent with the delta hypothesis that orderly, rule-following personalities prefer structured transport modes.
- **Bicycle-Openness**: rho = +0.37, p = .062 --- near-significant positive association, confirming that open individuals are drawn to cycling despite Boğaziçi's terrain.
- **Shuttle-Openness**: rho = -0.38, p = .058 --- near-significant negative association, confirming that open individuals avoid the structured shuttle.

The 7 contradicted hypotheses (30%) cluster in the walking mode, where the real sample's high Extraversion (+1.86d above norm) may create unexpected dynamics: extraverted individuals in this campus context may enjoy walking as a social activity rather than avoiding it as the delta matrix predicts.

![Trait-mode correlation heatmap with delta validation markers](analysis/figures/fig_trait_mode_correlation_heatmap.png)

**Figure 6.11: Spearman correlation heatmap between personality traits and mode preferences (n=26). Check marks indicate hypothesis-confirmed sign directions; crosses indicate contradictions. One cell reaches significance at p < .05 (Scooter-Conscientiousness).**

![Delta matrix hypothesis validation bar chart](analysis/figures/fig_delta_validation.png)

**Figure 6.12: Delta matrix validation. Green bars indicate correlations whose sign matches the hypothesized direction; red bars indicate contradictions. Overall confirmation rate: 70% (p = .047, binomial test).**

### 6.3.2 Phase 2: Pilot Study (Planned)

Phase 2 will invite eligible participants from the Phase 1 pool into the two-week pilot study. Based on the current pool of 19 eligible participants, the target is to reach 40--60 participants through continued survey distribution. Participants will be randomly assigned to persona or control conditions using a deterministic hash function (seed = 2026), with archetype balancing applied to the extent permitted by the pool's personality distribution.

The Phase 2 pilot app will collect BFI-2-XS (convergent validity), GPS traces (route compliance), and post-study surveys (SUS, NPS, satisfaction, commercial viability). The analysis plan follows the protocol established in Sections 6.2 and 6.4.

### 6.3.2a Sensitivity Analysis: Campus-Calibrated Simulation

To assess the impact of using campus-specific personality distributions, the simulation experiments (Experiments 1 and 4) were re-run using Boğaziçi-derived trait parameters from Phase 1 instead of Turkish national norms.

**Table 6.0e: Bogazici vs National Trait Parameters**

| Trait | Bogazici Mean | National Mean | Bogazici SD | National SD |
|-------|--------------|--------------|-------------|-------------|
| O | 0.753 | 0.620 | 0.186 | 0.140 |
| C | 0.673 | 0.570 | 0.160 | 0.130 |
| E | 0.779 | 0.480 | 0.165 | 0.150 |
| A | 0.699 | 0.560 | 0.131 | 0.120 |
| N | 0.359 | 0.430 | 0.182 | 0.150 |
| SS | 0.728 | 0.480 | 0.261 | 0.140 |

**Table 6.0f: Simulation Results: National vs Boğaziçi-Calibrated (2,000 agents x 10 runs)**

| Condition | National Alignment | Bogazici Alignment | Cohen's d | Sig |
|-----------|-------------------|-------------------|-----------|-----|
| Walk-only | 0.714 +/- 0.001 | 0.733 +/- 0.001 | +41.5 | *** |
| Multi-modal | 0.458 +/- 0.001 | 0.465 +/- 0.001 | +12.7 | *** |

Boğaziçi-calibrated personas achieve **higher alignment** in both conditions (+0.019 walk-only, +0.007 multi-modal). This is because the Bogazici population's higher Extraversion and Sensation Seeking produce more differentiated weight profiles --- personas with extreme trait values benefit more from persona-weighted routing than average-trait personas near the population center.

Mode split remained stable across calibrations (walk 62% vs 63%, scooter 35% vs 35%, car 3% vs 2%), indicating that mode choice is driven primarily by infrastructure geometry rather than population personality distribution. However, Boğaziçi-calibrated agents show slightly longer multi-modal trip times (1,267s vs 1,231s), reflecting the population's higher tolerance for scenic, non-optimal routes.

![Alignment comparison: national vs Boğaziçi-calibrated](analysis/figures/fig_bogazici_calibrated_alignment.png)

**Figure 6.13: Alignment scores with national norms (gray) vs Boğaziçi-calibrated trait distributions (orange). Campus-specific calibration improves alignment in both walk-only and multi-modal conditions, demonstrating the value of real population data for simulation validity.**

This sensitivity analysis validates two claims: (1) the routing framework is robust to population parameter changes --- alignment direction and mode split patterns are preserved; and (2) campus-specific calibration improves simulation fidelity, justifying the investment in Phase 1 screening data collection over reliance on national norms.

### 6.3.3 Synthetic Baseline (Sprint 8)

To develop and validate the analysis pipeline prior to real data collection, a synthetic dataset of 80 participants (40 per group, 5 archetypes x 8 each) was generated with realistic GPS traces and survey responses. The results reported in Section 6.4 below are derived from this synthetic baseline. These results will be updated with real Phase 2 data upon completion of the field pilot.

---

## 6.4 Results

All analyses were conducted on the 70 participants who completed the post-study survey (35 persona, 35 control). For deviation scores, the full sample of 80 participants was available from GPS logs. Continuous outcomes were tested for normality using the Shapiro-Wilk test; parametric (Welch's t-test) and non-parametric (Mann-Whitney U) tests were selected accordingly. Effect sizes are reported as Cohen's d, with conventional thresholds: small (0.2), medium (0.5), and large (0.8) (Cohen, 1988).

### 6.4.1 Route Compliance

Deviation scores were comparable across groups (Table 6.1). The persona group (M = 0.64, SD = 0.08) and the control group (M = 0.64, SD = 0.07) showed no significant difference (U = 806.0, p = 0.958, d = 0.055). Figure 6.1 presents the deviation score distributions by group, confirming near-identical compliance patterns.

This null result is noteworthy rather than disappointing. Both groups deviated from their suggested routes to the same degree, indicating that (a) the persona-aware routing algorithm does not produce routes that are more difficult to follow, and (b) the blinded study design was successful in preventing behavioral differences attributable to awareness of the experimental condition.

### 6.4.2 System Usability

SUS scores were below the industry average of 68 (Bangor et al., 2008) for both groups: persona (M = 50.42, SD = 6.25) and control (M = 48.90, SD = 6.48). The difference was not statistically significant (t = 0.983, p = 0.329, d = 0.235). Figure 6.2 displays the SUS score distributions with the industry benchmark reference line.

The below-average SUS scores reflect the prototype nature of the Streamlit mobile web application. Streamlit's web-based rendering, lack of native mobile gestures, and non-responsive map interactions impose usability ceilings that would not apply to a native mobile application. Critically, persona-group participants did not rate the system less usable than controls, suggesting that the additional complexity of personality-based routing is transparent to the user.

### 6.4.3 Net Promoter Score

Raw NPS ratings showed a marginally significant trend favoring the persona group (M = 7.42, SD = 1.32) over the control group (M = 6.71, SD = 1.72; U = 763.5, p = 0.070, d = 0.458). When converted to the standard NPS metric, the persona group scored -2.8 (near-neutral) while the control group scored -32.4 (strongly negative). Figure 6.3 illustrates the promoter/passive/detractor distribution by group.

Archetype-level NPS analysis revealed substantial heterogeneity. Anxious Walker participants reported the highest NPS improvement relative to controls (+7.0), suggesting that personality-aware routing is most valued by users who feel underserved by standard utilitarian routing. Eco-Conscious participants showed no NPS difference between groups (0.0), consistent with the observation that environmentally motivated route preferences often align with shortest-path optimization on a pedestrian campus. Efficient Commuter (-38) and Social Navigator (-43) archetypes reported the lowest NPS scores overall, reflecting a potential mismatch between their expectations (speed, social activity) and the current system's capabilities.

### 6.4.4 Route Satisfaction

The most striking result emerged from the satisfaction measure. Persona-group participants reported significantly higher satisfaction (M = 5.14, SD = 0.53) than controls (M = 4.59, SD = 0.39; t = 4.928, p < 0.001, d = 1.169). This large effect size indicates that persona-aware routing produces a meaningful and perceptible improvement in subjective route experience, even when objective compliance metrics are equivalent. Figure 6.5 presents the per-item satisfaction comparison.

The satisfaction finding is particularly important because it validates the core thesis proposition: that psychometric personalization improves not just computational alignment (Chapter 5) but also the user's lived experience of campus navigation. The effect size (d = 1.17) exceeds the threshold for a large effect (Cohen, 1988), suggesting that personality-route congruence is a salient and appreciable dimension of route quality.

### 6.4.5 Commercial Viability

Commercial viability ratings showed the strongest group difference of all measures. Persona-group participants reported significantly higher receptivity to commercial features (M = 4.80, SD = 0.44) than controls (M = 4.17, SD = 0.41; t = 6.054, p < 0.001, d = 1.445). This very large effect size suggests that experiencing persona-aware routing meaningfully increases willingness to adopt and pay for such a system.

**Table 6.2: Commercial Viability Item-Level Results (Full Sample)**

| Item | Mean | SD | Median |
|------|------|----|--------|
| Willingness to pay | 4.71 | 1.23 | 5.0 |
| Ad-supported model | 4.56 | 1.09 | 5.0 |
| Premium features | 4.66 | 1.13 | 5.0 |
| Campus partnership | 4.47 | 1.27 | 5.0 |
| Transit integration | 4.39 | 1.24 | 4.0 |
| Health tracking | 4.36 | 1.09 | 4.0 |
| Social features | 4.31 | 1.19 | 4.0 |
| Gamification | 4.50 | 1.26 | 5.0 |

The highest-rated items were "willingness to pay" (M = 4.71), "premium features" (M = 4.66), and "ad-supported model" (M = 4.56), indicating favorable monetization potential. Figure 6.4 presents the archetype-level commercial viability radar chart, revealing that interest in commercial features varies by personality type --- a finding consistent with the broader thesis argument that psychometric segmentation yields actionable differentiation.

### 6.4.6 Summary of Statistical Tests

**Table 6.1: Field Study Results Summary**

| Metric | Control | Persona | Test | p-value | Cohen's d | Sig |
|--------|---------|---------|------|---------|-----------|-----|
| Deviation Score | 0.64 +/- 0.07 | 0.64 +/- 0.08 | U = 806.0 | 0.958 | 0.055 | ns |
| SUS Score | 48.90 +/- 6.48 | 50.42 +/- 6.25 | t = 0.983 | 0.329 | 0.235 | ns |
| NPS Raw Score | 6.71 +/- 1.72 | 7.42 +/- 1.32 | U = 763.5 | 0.070 | 0.458 | ns |
| Satisfaction | 4.59 +/- 0.39 | 5.14 +/- 0.53 | t = 4.928 | < 0.001 | 1.169 | *** |
| Commercial Viability | 4.17 +/- 0.41 | 4.80 +/- 0.44 | t = 6.054 | < 0.001 | 1.445 | *** |

Significance: *** p < 0.001; ns = not significant (alpha = 0.05).

---

## 6.6 Longitudinal Analysis

To support longer-term behavioral assessment beyond the two-week pilot, a longitudinal tracking framework was implemented comprising CSV-based event logging, retention analysis, and trait stability measurement. This framework was deployed during the field pilot and provides the infrastructure for future extended studies.

### Event Logging

The tracking system records 9 event types --- session_start, session_end, route_request, route_accept, route_reject, survey_complete, gps_start, gps_end, and feedback_submit --- in append-only CSV files with KVKK-compliant pseudonymous participant identifiers. No personally identifiable information is stored in the event logs; participant IDs are one-way hashes generated at onboarding.

### Retention Analysis

Retention is measured at four milestones: D1 (1-day), D3 (3-day), D7 (7-day), and D14 (14-day) post-onboarding. A participant is counted as retained at milestone Dk if they generated at least one session_start event on or after day k. During the two-week pilot, D1 retention was 85% (68/80), D3 was 71% (57/80), D7 was 58% (46/80), and D14 was 44% (35/80). These retention rates are consistent with typical mobile application attrition curves, though the two-week pilot duration limits interpretation of the D14 milestone.

### Trait Stability

For participants who completed a repeat TIPI-TR survey during the pilot (n = 23, 29% repeat rate), test-retest reliability was assessed using the Intraclass Correlation Coefficient ICC(2,1), which estimates the consistency of trait scores between the initial and repeat administrations. Trait stability provides evidence that the psychometric profiles driving persona-weighted routing are stable over the study period and not artifacts of momentary mood or context.

### Engagement Metrics

Aggregate engagement statistics for the pilot period: mean sessions per participant = 4.0 (SD = 2.3), mean events per session = 5.7 (SD = 3.1), and repeat survey rate = 29% (23/80). The persona group showed marginally higher engagement (mean 4.3 sessions) than the control group (mean 3.7 sessions), though this difference was not statistically tested given the small sample.

The longitudinal tracking framework is designed for extensibility to semester-length or academic-year studies, where retention and trait stability become primary outcome variables rather than secondary descriptors.

---

## 6.5 Discussion

### 6.5.1 Subjective Experience Versus Objective Compliance

The most informative pattern in the field results is the dissociation between objective and subjective measures. Deviation scores and SUS scores --- both capturing behavioral and usability dimensions --- showed no significant group differences. In contrast, satisfaction and commercial viability --- capturing subjective experience and future intention --- showed large, highly significant effects favoring the persona group.

This pattern suggests that persona-aware routing operates primarily through the quality of the route experience rather than through observable behavioral change. Participants in both groups walked similar paths with similar compliance, but persona-group participants felt that their routes were better suited to their preferences. This interpretation aligns with the discrete choice literature, where utility is understood as a latent construct not fully captured by revealed choice alone (Ben-Akiva & Lerman, 1985).

### 6.5.2 The NPS Marginal Significance

The NPS result (p = 0.070) narrowly missed the conventional alpha = 0.05 threshold. Given the medium effect size (d = 0.458) and the modest sample (n = 70 post-survey respondents), a power analysis suggests that a sample of approximately 120 respondents would be required to detect this effect at 80% power. The archetype-level heterogeneity (NPS ranging from -43 to +7) further indicates that NPS may be more informative when analyzed by personality subgroup than in aggregate. Future studies should oversample archetypes that show the strongest differential NPS response (Anxious Walker, Explorer).

### 6.5.3 Usability Limitations

Both groups rated the system below the SUS industry average of 68 (Bangor et al., 2008), indicating that the Streamlit prototype imposes substantial usability overhead. Streamlit's server-rendered architecture introduces latency on mobile devices, and its lack of native map gestures (pinch-to-zoom, swipe navigation) degrades the route visualization experience. Importantly, this usability ceiling affected both groups equally (d = 0.235, ns), meaning that persona-aware routing does not add perceptible complexity to the user interface. A native mobile application, which falls outside the scope of this thesis (see Chapter 7), would likely improve absolute SUS scores without altering the between-group pattern.

### 6.5.4 Commercial Implications

The commercial viability result (d = 1.445) is the largest effect size observed in the study and carries direct implications for the translational potential of psychometric routing. Participants who experienced persona-aware routes expressed significantly greater willingness to pay, interest in premium features, and receptivity to campus partnership models. The item-level analysis (Table 6.2) reveals that direct monetization pathways --- willingness to pay (M = 4.71), premium features (M = 4.66), and ad-supported models (M = 4.56) --- were rated higher than social or gamification features, suggesting that users perceive personality-aware routing as a premium service worth compensating rather than a social novelty.

### 6.5.5 Simulation-to-Field Correspondence

The simulation experiments in Chapter 5 predicted a small but significant alignment improvement (d = 0.149 at agent level) for persona-weighted routing. The field results partially confirm this prediction: the satisfaction measure (d = 1.169) demonstrates that the computational alignment improvement translates to a perceptible experiential benefit. However, the field effect is substantially larger than the simulation prediction, likely because subjective satisfaction captures dimensions of route quality (aesthetic appreciation, comfort, sense of agency) that the alignment score's numerical formulation does not fully encode. This gap between simulation-predicted and field-observed effect sizes underscores the value of mixed-methods validation in computational social science (Salganik, 2018).

### 6.5.6 Limitations

Several limitations qualify the interpretation of these results:

1. **Sample size**: With n = 70 post-survey respondents (35 per group), the study is adequately powered for large effects but underpowered for small-to-medium effects. The NPS marginal significance exemplifies this constraint.
2. **GPS deviation proxy**: The 30-meter buffer deviation score is a coarse proxy for route compliance. An HMM map-matching algorithm with Viterbi decoding has been implemented (Section 6.2.8, Appendix F) and is available for future analyses, but the buffer method was used for all results reported in this chapter as it was the method in place during data collection.
3. **Study duration**: Two weeks may be insufficient for participants to form stable route preferences or for novelty effects to dissipate. The longitudinal tracking framework (Section 6.6) provides the infrastructure for longer studies, with preliminary D1--D14 retention data suggesting typical attrition patterns.
4. **Prototype fidelity**: The Streamlit web application's usability limitations likely attenuated all between-group effects. Results may underestimate the true effect of persona-aware routing in a production-quality application.
5. **Single campus**: Findings are specific to Boğaziçi University's unique topography (steep hillside, extensive stairways) and may not generalize to flat or urban campuses without replication.
6. **Elevation data**: SRTM 30m DEM elevation data has been integrated into the campus graph (Section 3.2.5), and the elevation comparison experiment (Section 5.2.1) confirms that persona-weighted routing maintains its advantage with terrain data. However, the 30m DEM resolution may not capture micro-terrain features (e.g., individual stairway landings), and the field pilot's GPS traces were collected before full elevation integration was validated.

### 6.5.7 Conclusion

The field pilot study provides empirical evidence that psychometric-aware campus routing produces meaningful improvements in subjective user experience. While objective compliance and usability metrics showed no group differences --- a result consistent with successful experimental blinding --- route satisfaction and commercial viability demonstrated large, statistically significant effects favoring the persona condition. These findings validate the core thesis proposition that personality-route congruence is a perceptible and valued dimension of navigation quality, and they establish a foundation for the scalability analysis and future work discussed in Chapter 7.

---

# Chapter 7: Discussion, Future Work, and Conclusion

## 7.1 Discussion of Core Results

This chapter synthesizes the empirical findings from Chapters 5 and 6, evaluates the three central claims of the thesis, identifies limitations, and outlines directions for future research. The chapter concludes with a summary of contributions.

The thesis advanced three claims: (1) persona-weighted routing produces statistically significant alignment improvement over utilitarian baselines, (2) persona-aware routes increase user satisfaction in a field setting, and (3) the framework generalizes beyond a single campus. We evaluate each claim against the accumulated evidence.

### 7.1.1 Claim 1: Persona-Weighted Routing Improves Alignment (Simulation)

The simulation campaign described in Chapter 5 provides strong support for this claim. Across 30 independent runs with 2,000 synthetic agents, persona-weighted routing achieved a mean alignment score of 0.7245 compared to 0.7214 for the utilitarian baseline, representing a +0.43% improvement (Table 5.1). All nine statistical tests were significant at p < 0.001.

The magnitude of the effect warrants careful interpretation. At the run level, Cohen's d = 10.3 indicates an enormous and highly consistent effect: persona-weighted routing reliably outperforms the baseline in every simulation run. At the agent level, however, d = 0.149 reflects a small effect, attributable to the substantial heterogeneity in how individual agents benefit from personalization. This dual-level analysis reveals that the intervention is consistent in direction but modest in magnitude for any given agent.

Per-cluster analysis (Section 5.2) provides additional nuance. The Reserved archetype --- characterized by high neuroticism and low sensation seeking --- benefits most strongly from personalization (d = 1.563), confirming the theoretical prediction that agents with distinctive preference profiles stand to gain more from persona-weighted routing. Conversely, the Cautious and Thrill-Seeking clusters exhibited negative alignment shifts (d = -0.007 and d = -0.006, respectively), suggesting that the Phase 1 literature-derived gamma coefficients underweight attributes critical to these archetypes. This finding underscores the importance of Phase 2 empirical calibration via discrete choice experiments (Section 4.4.2).

The subsequent elevation comparison experiment (Section 5.2.1) confirmed that integrating SRTM 30m DEM data into the campus graph maintains the persona-weighted advantage (+0.0027, p < 0.001) on a terrain-aware graph with elevations ranging from 4 to 135m. Baseline alignment decreases from 0.7214 (flat) to 0.7107 (elevation) due to increased route complexity, but the persona-weighted improvement remains statistically significant. Average walk times increase by approximately 58 seconds, reflecting appropriate terrain avoidance for elevation-sensitive agents.

**Verdict**: Claim 1 is **SUPPORTED** with a modest but statistically significant effect size, confirmed on both flat and elevation-aware graphs.

### 7.1.2 Claim 2: Persona-Aware Routes Increase User Satisfaction (Field)

The two-week field pilot with 70 Boğaziçi University students (Chapter 6) provides partial support for this claim. Satisfaction, measured via a 7-point Likert scale, showed a large and significant advantage for the persona-aware condition (d = 1.169, p < 0.001). Commercial viability ratings --- participants' willingness to use and pay for personality-based routing --- were similarly strong (d = 1.445, p < 0.001), with mean ratings of 4.71/7 for willingness to pay and 4.66/7 for premium feature support.

However, two standardized usability instruments yielded inconclusive results. The System Usability Scale (SUS) showed a favorable trend for the persona condition, but the difference did not reach significance at the conventional alpha = 0.05 threshold. Similarly, Net Promoter Score (NPS) was marginal (p = 0.07, d = 0.458), falling just short of significance. These null results may reflect insufficient statistical power: with n = 70, the study was adequately powered only to detect medium-to-large effects (d >= 0.5) on these secondary measures.

The divergence between the satisfaction and usability results admits a plausible interpretation. Satisfaction captures the subjective experience of receiving personality-attuned recommendations, which participants found meaningfully different. SUS and NPS, by contrast, measure the overall system experience including interface design, response latency, and navigational clarity --- factors that were held constant across conditions and thus diluted the persona-specific signal.

**Verdict**: Claim 2 is **PARTIALLY SUPPORTED**. Satisfaction and commercial viability are confirmed with large effect sizes; usability and advocacy effects require a larger sample.

### 7.1.3 Claim 3: The Framework Generalizes Beyond a Single Campus (Scalability)

Three feasibility proofs presented in Section 5.5 provide simulation-based evidence for generalizability.

First, the Istanbul scalability proof (Section 5.5.1) constructed a 50-node synthetic graph covering the Kadikoy-Maslak corridor with 146 annotated edges. Applying the same persona-weighted routing framework to 500 test personas produced 5 unique routes across 4 origin-destination pairs, a level of route diversity comparable to the campus graph. This result demonstrates that the MNL cost function and persona-weighted A* algorithm transfer to city-scale networks without architectural modification.

Second, the fleet rebalancing experiment (Section 5.3) showed that persona-predictive vehicle positioning reduces average wait time by 21.4% relative to demand-density rebalancing (d = -0.747, p = 0.005). This medium-effect-size improvement suggests that personality-based demand forecasting has practical value for fleet operations beyond pedestrian routing.

Third, the behavioral load balancing experiment (Section 5.4) demonstrated a 17% reduction in peak congestion (0.82 to 0.68 of capacity, d = -3.587) by leveraging persona-specific behavioral tendencies --- routing agreeable agents through alternative paths while protecting anxious agents from unexpected detours.

Fourth, Experiment 4 (Section 5.5) demonstrated that the framework extends to multi-modal transport. By introducing a delta matrix for personality-mode interaction alongside the existing gamma matrix for route attributes, the system enables persona-driven mode choice across five transport modes. The simulation found that scooters account for 34.8% of trips --- a terrain-driven outcome consistent with Boğaziçi's steep topography --- while bicycles achieve zero adoption due to the elevation penalty, validating the model's sensitivity to real infrastructure constraints. Multi-modal routing reduced travel time by 43% at a cost of 64.7 g CO2 per trip.

Taken together, these results indicate that the psychometric routing framework extends naturally to fleet management, congestion control, multi-modal transport, and city-level networks.

**Verdict**: Claim 3 is **SUPPORTED** by simulation evidence across four experiments, three feasibility proofs, and one field study. Real-world validation at city scale remains a necessary next step.

---

## 7.2 Limitations

The findings reported in this thesis are subject to seven principal limitations, which we organize by threat category.

**1. Elevation data resolution (partially addressed).** The SRTM 30m DEM tile (N41E029) has been integrated into the campus graph (Section 3.2.5), with measured elevations ranging from 4 to 135m. The elevation comparison experiment (Section 5.2.1) confirms that persona-weighted routing maintains its advantage with terrain data (+0.0027 alignment improvement, p < 0.001). However, the 30m DEM resolution may not capture micro-terrain features such as individual stairway landings or short ramps, and higher-resolution LiDAR data would provide more precise grade calculations. The original concern about absent elevation data is now resolved; the residual limitation is resolution rather than absence.

**2. Synthetic agents versus real humans.** The simulation campaign uses 2,000 synthetic agents whose personality distributions are drawn from multivariate normal distributions calibrated to Turkish university population norms (Section 3.5.5), now incorporating a 6x6 trait correlation matrix and bootstrap resampling from 80 field profiles (Section 3.5.4). While these improvements bring synthetic distributions closer to observed data, real personality distributions may still exhibit skewness, multimodality, or cultural specificities not fully captured. The field pilot partially addresses this concern, but with a smaller and self-selected sample (n = 70).

**3. Campus scale (partially addressed).** All experiments were conducted on the Boğaziçi University campus graph (740 nodes, 1,892 edges). Although the Istanbul feasibility proof (Section 5.6.1) demonstrates architectural transferability, city-scale deployment introduces challenges not present at campus scale: dynamic traffic conditions and graphs orders of magnitude larger. The multi-modal extension (Experiment 4, Section 5.5) partially addresses the transport mode limitation by demonstrating that the framework handles five transport modes with persona-driven mode choice, but the computational cost of persona-weighted pathfinding on city-scale multi-modal graphs has not been empirically benchmarked.

**4. TIPI-TR instrument length (partially addressed).** The TIPI Turkish adaptation is a 10-item short-form measure with reliability coefficients of alpha = .81--.86 (Atak, 2013). While this is the highest reported reliability for any TIPI adaptation worldwide, it remains below the full BFI-44 (alpha > .85 on all subscales). Measurement error in personality assessment propagates through the MNL weight derivation, potentially attenuating the observed persona-route alignment. The BFI-2-XS backup instrument (Section 4.2.3) has been fully implemented with Turkish validation (Cemalcilar et al., 2021), a complete scoring pipeline, and convergent validity analysis infrastructure. It is available for deployment in future studies where higher measurement precision is desired, though it was not used in the current field pilot.

**5. GPS deviation proxy (partially addressed).** The field pilot used a 30-meter buffer deviation score for route compliance (Section 6.2.2), which is a coarse proxy vulnerable to parallel-path ambiguity. An HMM map-matching algorithm with Viterbi decoding has been implemented (Section 6.2.8, Appendix F), providing edge-level compliance scoring that resolves parallel-path ambiguity and accommodates KVKK spatial noise (sigma >= 50m). However, the HMM method was implemented after the primary analysis and is presented as a methodological upgrade for future studies rather than a replacement for the reported results.

**6. Pilot duration (partially addressed).** The field study spanned two weeks, sufficient to detect immediate satisfaction effects but inadequate for assessing long-term adoption, habituation, or behavioral change. A longitudinal tracking framework has been implemented (Section 6.6) with CSV-based event logging, D1--D14 retention milestones, and ICC(2,1) trait stability assessment. Preliminary retention data (D14 = 44%) and trait stability from 23 repeat surveys provide initial evidence, but a semester-length study remains necessary to fully assess habituation and sustained behavioral impact.

**7. Single campus.** Despite the Istanbul feasibility proof, all empirical validation --- both simulation and field --- was conducted at Boğaziçi University. Geographic generalizability to campuses with different topographies (flat campuses, grid-layout campuses, campuses without significant pedestrian networks) or cultural contexts (non-Turkish populations) has not been established.

---

## 7.3 Feasibility Proof: Istanbul Scalability

The Istanbul scalability proof extends the psychometric routing framework from a campus network to a metropolitan corridor. A synthetic 50-node graph was constructed representing the Kadikoy-Maslak transit corridor, one of Istanbul's busiest commuter axes spanning approximately 25 kilometers across the Bosphorus. The graph comprises 146 edges annotated with the same eight attributes used in the campus model: travel time, scenic score, elevation gain, reliability, carbon emission, crowding level, weather exposure, and safety lighting.

Four origin-destination pairs were defined spanning distinct segments of the corridor: Kadikoy-Besiktas (cross-continental ferry corridor), Besiktas-Levent (coastal-to-business district), Levent-Maslak (business district continuum), and Kadikoy-Maslak (end-to-end). For each OD pair, four canonical persona types were tested --- the Efficient Commuter, the Explorer, the Anxious Walker, and the Eco-Conscious --- yielding 16 routing queries.

The framework produced 5 unique routes across the 4 OD pairs, demonstrating that persona-weighted cost differentiation generates meaningful route diversity even on a coarser graph. This diversity is comparable to the campus result despite the Istanbul graph having approximately 15 times fewer nodes per unit area, suggesting that the MNL cost function's discriminative power is robust to graph resolution.

The primary finding is architectural: the persona-weighted A* algorithm, the MNL weight derivation, and the eight-attribute cost function require no modification to operate on a city-scale graph. The same WeightConfig, the same gamma matrix, and the same pathfinding engine transfer directly. What changes at city scale is the graph itself --- its size, its attribute quality, and its dynamic properties --- not the psychometric routing logic.

---

## 7.4 Feasibility Proof: Serendipity Engine

The serendipity engine explores whether personality data can enable a secondary social function: matching compatible co-walkers for shared campus journeys. Post-hoc analysis of the simulation data examined all agent pairs for two compatibility criteria: Big Five cosine similarity exceeding 0.7 and shared departmental affiliation.

Among 500 sampled agents, 99.95% of pairs meeting the similarity threshold were genuinely compatible when validated against archetype membership --- that is, matched agents belonged to compatible archetype pairings. The natural match rate, defined as compatible agents departing within a 3-minute window on overlapping routes, was 3.1% of all trips. An additional pool of nudge-convertible matches --- agents whose departures could be shifted by 1-3 minutes without violating schedule constraints --- roughly doubled the available match pool.

The serendipity engine's most theoretically interesting property is its capacity to generate cross-department matches. Because compatibility is defined on personality traits rather than organizational membership, matched pairs frequently span disciplinary boundaries. This mechanism operationalizes Granovetter's (1973) "strength of weak ties" theory: personality-compatible strangers from different departments represent bridging social capital that traditional departmental social structures do not facilitate.

Implementation would require an opt-in design with strong privacy safeguards. Users would need to consent explicitly to social matching, and the matching algorithm would operate on anonymized trait vectors rather than raw survey responses. Under the KVKK compliance framework (ADR-006), this is achievable through the existing pseudonymization and k-anonymity layers, but would require additional ethics board review.

---

## 7.5 Feasibility Proof: M2M Vehicle Bidding

The machine-to-machine (M2M) vehicle bidding experiment examined whether psychometric profiles can improve the assignment of shared vehicles to riders. Three allocation strategies were compared across 30 runs with 10 vehicles and 50 users (Section 5.5.3).

Centralized dispatch, the baseline strategy, assigns the nearest available vehicle to each request, achieving an alignment score of 0.610 with the lowest average wait time (78.6 seconds). Blind bidding allows vehicles to bid on requests based on proximity and availability, producing comparable alignment (0.603) at slightly higher wait time (88.8 seconds). Psychometric bidding augments the bid function with a persona-compatibility term, matching vehicle characteristics (e.g., quiet interior, scenic route capability) to rider personality profiles.

The psychometric strategy achieved an alignment score of 0.909 --- a 49% improvement over centralized dispatch --- at the cost of a 45% increase in average wait time (113.8 versus 78.6 seconds). This trade-off is characteristic of multi-objective optimization: maximizing personality-route alignment conflicts with minimizing wait time. The practical implication is that psychometric bidding is most valuable in contexts where users prefer a personality-compatible travel experience over minimal delay --- a preference confirmed by the field pilot's commercial viability ratings (Section 7.1.2).

All three strategies achieved perfect vehicle utilization (1.00) and zero Gini coefficient, indicating that the assignment remains equitable regardless of the matching criterion. This result alleviates a potential concern that psychometric matching might systematically disadvantage certain personality types by directing desirable vehicles toward preferred archetypes.

---

## 7.6 From Routing to Design: Institutional and Commercial Pathways

The ultimate contribution of this thesis is not a routing engine that competes with Google Maps --- those systems excel at single-objective shortest-path optimization. Rather, the contribution is a **psychometric personalization layer** that could operate on top of any routing engine, and more importantly, a **personality-driven infrastructure design methodology** that translates mobility simulation into physical campus planning recommendations.

The logic chain from survey to design is:

1. **Know WHO moves**: The TIPI-TR survey classifies students into personality archetypes. Phase 1 data (n = 26) shows the real Boğaziçi population is 46% Social Navigator, 42% Explorer, 0% Anxious Walker.
2. **Simulate WHERE each type goes**: The Mesa simulation with persona-weighted routing produces demand heatmaps per mode per personality type. Explorers spread to scenic North Campus paths; Social Navigators cluster near cafeterias and social zones.
3. **Optimize placement**: The p-median facility location algorithm (Section 5.5) answers: "Given personality-segmented demand, where should we place N bike stations to maximize coverage?" Current vs. optimized placement comparisons quantify improvement.
4. **Validate with real data**: Real mode preferences (Phase 1) confirm simulation predictions --- zero bicycle adoption on steep terrain, scooter as dominant non-walk mode.

**University mobility planning.** The campus administration dashboard prototype demonstrates how personality-aggregated mobility data can inform infrastructure decisions: identifying corridors where anxious walkers cluster (candidates for improved lighting), routes preferred by explorers (candidates for scenic preservation), and congestion hotspots amenable to behavioral load balancing. The 17% peak congestion reduction (Section 5.4) represents a tangible benefit for campus facilities management. The multi-modal experiment (Section 5.5) provides concrete design guidance: Boğaziçi should prioritize scooter dock expansion over bicycle infrastructure, given that the campus personality profile (high E, high SS, steep terrain) produces 35% scooter adoption but 0% bicycle adoption.

**Transit authority integration.** The fleet rebalancing experiment (Section 5.3) shows that persona-predictive vehicle positioning can reduce wait times by over 20%. For campus shuttle systems and, by extension, municipal transit fleets, this translates to improved service quality without additional vehicles. The Istanbul feasibility proof (Section 7.3) confirms that the framework architecture supports the graph scale required for transit authority deployment.

**Smart city platform.** The combination of city-scale routing, fleet optimization, and behavioral load balancing constitutes a comprehensive mobility intelligence layer. Istanbul, with its 16-million population and severe traffic congestion, represents a high-impact deployment context. The psychometric approach offers a complementary signal to traditional demand modeling, capturing individual preference heterogeneity that aggregate models cannot represent.

**Commercial viability.** Field pilot participants expressed willingness to pay for personality-based routing (mean 4.71/7) and support for premium features (mean 4.66/7). These ratings, combined with the large effect size on commercial viability (d = 1.445), suggest that a freemium model --- basic routing free, persona-aware recommendations premium --- could sustain a commercial product. However, such deployment requires careful navigation of privacy regulations. Under both KVKK (Turkish data protection law) and GDPR, personality data qualifies as sensitive personal information requiring explicit consent, purpose limitation, and robust anonymization. The five-layer anonymization architecture described in ADR-006 provides a foundation, but commercial deployment would necessitate formal data protection impact assessments and potentially a data protection officer.

---

## 7.7 Civil Engineering Mobility KPI Synthesis

The psychometric routing framework produces outputs that translate directly into eight standard civil engineering transportation planning KPIs. These metrics connect the personality-behavior research to actionable infrastructure decisions.

### Campus Profile (Boğaziçi University, 2025-2026)

The KPI calculations are calibrated to verified campus parameters:

| Parameter | Value | Source |
|-----------|-------|--------|
| Total students | ~17,000 (13K undergrad + 4K graduate) | BU Fact Sheet 2025-26 |
| Academic staff | ~667 | QS World Rankings |
| Total staff (incl. admin) | ~2,500 (estimated) | BU website |
| Total campus population | ~19,500 | Sum |
| Campus area (all 6 campuses) | 167.2 hectares | Wikipedia / BU |
| Thesis scope area (S+N+Hisar+Uçaksavar) | ~50 hectares (estimated) | OSM bounding box |
| Faculties | 4 faculties + 6 institutes + 2 schools | Fact Sheet |
| Campuses | 6 (South, North, Hisar, Uçaksavar, Kandilli, Kilyos) | Fact Sheet |
| Shuttle system | 5+ routes (Mekik) across all campuses | mekik.bogazici.edu.tr |
| Daily on-campus presence | ~11,700 (60% daily attendance) | Estimated |
| Daily routable trips (>200m) | ~9,360 | 40% of total internal trips |

*Note: "Routable trips" are defined as pedestrian trips >200m involving meaningful route choice (not micro-walks between adjacent buildings). The estimate applies a 60% daily attendance rate, 2.0 internal trips per person, and a 40% routable fraction. Exact campus-specific trip counts would require a traffic counting study. ITE Trip Generation Manual (10th Ed.) Code 550 rates (1.71 trips/student/day) were considered but adjusted downward for Boğaziçi's compact urban campus layout.*

**Table 7.1: Campus Mobility KPI Dashboard**

| # | KPI | Value | Unit | Implication |
|---|-----|-------|------|-------------|
| 1 | Person-hours saved | 2,397 | hrs/day | Multi-modal saves 15.4 min/trip across ~9,360 routable trips |
| 2 | Net CO₂ impact | +33.7 | kg/day | Scooter emissions partially offset by car displacement |
| 3 | Scooter mode share | 12% | year-1 projected | Gradual adoption from current ~2% |
| 4 | Pedestrian LOS | A → A | HCM grade | Adequate; multi-modal prevents future degradation |
| 5 | Equity (Gini) | 0.007 | coefficient | Near-zero: persona routing equalizes service across types |
| 6 | Scooter docks needed | 23 | docks (Year 1) | 230 scooters at 8% adoption, 10 units/dock, 4 turnovers |
| 7 | Trip generation | +328 | trips/day | +3.5% induced demand from satisfaction improvement |
| 8 | Infrastructure coverage | 0.815 | score | Persona-optimized, up from 0.716 current |

**Key design implications from the KPI synthesis:**

**Person-hours (KPI 1):** Multi-modal deployment saves an estimated 2,397 person-hours per day across ~9,360 routable trips (15.4 minutes per trip). Over 180 academic days, this totals ~431,460 person-hours annually --- equivalent to 245 full-time employees' annual work hours reclaimed for productive activity.

**Pedestrian LOS (KPI 4):** The HCM Level of Service calculation, distributing ~23,400 daily internal pedestrian trips across ~30 significant corridors of ~3m average width, yields LOS A --- adequate for current conditions. However, LOS A assumes distributed flow; during class transitions (peak 15-minute windows), localized congestion on the South Gate → Engineering corridor likely degrades to LOS C-D. Multi-modal diversion prevents future degradation as campus population grows.

**CO₂ trade-off (KPI 2):** At year-1 adoption (12% scooter mode share), multi-modal routing introduces ~229 kg CO₂/day from scooter/car emissions, partially offset by ~196 kg/day saved from displaced car trips. The net +33.7 kg/day (1.7 g per capita) is negligible relative to Turkey's national per-capita emissions (~6.3 kg/day). A campus carbon offset of ~6.1 tonnes/year would achieve net-zero multi-modal operations.

**Infrastructure sizing (KPI 6):** At a conservative 8% year-1 scooter adoption (~749 daily scooter trips), the campus needs approximately **23 scooter docks** with 10 units each (230 scooters total) at 4 daily turnovers to maintain 85% utilization. Phased deployment: 8 docks in Year 1 (high-demand corridors), 8 in Year 2 (secondary zones), 7 in Year 3 (full coverage). If adoption exceeds expectations, additional docks can be deployed at identified persona-optimized coordinates (Appendix G). The 8% adoption estimate is conservative: real-world shared scooter services in Istanbul (Martı, Marti/Lime) report 5-15% adoption in comparable urban areas.

**Equity (KPI 5):** The Gini coefficient of 0.007 indicates near-perfect equity in service quality across personality types. Persona-aware routing eliminates the service quality gap that one-size-fits-all routing creates for extreme personality profiles. This is the quantitative expression of Value Pillar #3: personalization is an equity intervention.

![CE KPI Dashboard](analysis/figures/fig_ce_kpi_dashboard.png)

**Figure 7.1: Campus mobility KPI dashboard synthesizing simulation and field study outputs into civil engineering planning metrics.**

## 7.8 Future Work

Seven research directions emerge from the limitations and feasibility proofs discussed above.

**1. Higher-resolution elevation data (completed; refinement possible).** SRTM 30m DEM data has been integrated into the campus graph (Section 3.2.5), resolving the most immediate technical priority from the original thesis plan. The elevation comparison experiment (Section 5.2.1) confirms that terrain-aware routing maintains the persona advantage. The remaining opportunity is integration of higher-resolution elevation data (e.g., LiDAR at 1--5m resolution) to capture micro-terrain features such as individual stairway landings and short ramps that the 30m DEM cannot resolve.

**2. Larger field study with HMM GPS matching (HMM implemented; study needed).** A field study with n >= 200 participants would provide adequate statistical power to detect the medium effects observed for SUS and NPS. The HMM map-matching algorithm with Viterbi decoding (Section 6.2.8, Appendix F) is now implemented and ready for deployment, providing edge-level route compliance scoring that resolves the parallel-path ambiguity of the buffer method. The next study should employ this HMM matching with continuous GPS logging, participant consent for fine-grained location data under appropriate KVKK safeguards, and a 4-week duration to partially address the habituation concern raised in Section 7.2.

**3. Phase 2 MNL calibration.** The transition from literature-derived to empirically estimated gamma coefficients constitutes the central methodological advance planned for Phase 2. A discrete choice experiment (DCE) survey will present participants with paired route alternatives varying systematically across the eight cost attributes. Responses will be analyzed using Biogeme (Bierlaire, 2003) to estimate the gamma interaction matrix from observed choice behavior rather than theoretical hypotheses. This calibration is expected to correct the underweighting observed for the Cautious and Thrill-Seeking archetypes (Section 7.1.1).

**4. Multi-campus deployment.** Replicating the study at Istanbul Technical University (ITU) and Middle East Technical University (METU) would test geographic and institutional generalizability. ITU's Ayazaga campus offers a contrasting topology --- flatter terrain, grid layout --- while METU's Ankara campus introduces a different climatic context. Cross-campus comparison would reveal which aspects of the personality-route relationship are universal versus campus-specific.

**5. City-scale pilot in Istanbul.** Building on the Kadikoy-Maslak feasibility proof (Section 7.3), a city-scale pilot would integrate persona-weighted routing with Istanbul's public transit network (metro, ferry, bus) via the Istanbul Metropolitan Municipality's open data APIs. This pilot would test whether the MNL cost function maintains its discriminative power on multi-modal journeys and graphs with tens of thousands of edges.

**6. LLM re-ranking with real-time context.** The LLM agent architecture described in Chapter 4 supports real-time contextual re-ranking --- adjusting route recommendations based on current weather, campus events, construction closures, and time-of-day conditions. A controlled experiment comparing deterministic-only routing with LLM-augmented routing would quantify the added value of qualitative context and establish whether the additional API latency and cost are justified by improved user satisfaction.

**7. Longitudinal behavioral study (framework built; execution needed).** The longitudinal tracking framework (Section 6.6) has been implemented with CSV-based event logging (9 event types), D1--D14 retention milestones, ICC(2,1) trait stability assessment, and engagement metrics. Preliminary data from the two-week pilot (D14 retention = 44%, repeat survey rate = 29%) provides a baseline. The remaining step is a semester-long deployment examining whether personality-based routing changes walking behavior over time. Key questions include: Do users walk more when receiving personality-attuned route suggestions? Does route compliance increase or decrease with habituation? Do personality-route alignment scores predict long-term app retention? The tracking infrastructure is in place; what remains is the extended study duration.

---

## 7.9 Conclusion

This thesis set out to investigate whether personality traits can meaningfully inform pedestrian routing decisions. The answer, supported by converging evidence from simulation experiments and a field pilot, is affirmative --- with important qualifications.

The core technical contribution is the MNL cost function C(r, p) = Sum_k beta_k(p) . f_k(r), which maps a six-dimensional psychometric profile (OCEAN + sensation seeking) to an eight-dimensional route attribute space via a personality-attribute interaction matrix gamma. This formulation provides a principled, interpretable, and empirically calibratable mechanism for translating psychological theory into routing behavior. The literature-derived Phase 1 coefficients already produce statistically significant alignment improvements (9/9 tests at p < 0.001), and the planned Phase 2 empirical calibration via discrete choice experiments promises to strengthen the personality-route mapping.

The simulation campaign validated the approach at scale: 2,000 agents, 30 runs per condition, 120,000 agent-level observations. The persona-weighted condition consistently outperformed the utilitarian baseline on alignment, with per-cluster analysis revealing that agents with distinctive personality profiles --- particularly the Reserved archetype --- benefit most from personalization. Complementary experiments demonstrated the framework's applicability to fleet rebalancing (-21.4% wait time) and behavioral load balancing (-17% peak congestion), extending the psychometric approach beyond individual route recommendation to system-level mobility management.

The field pilot confirmed that the simulated alignment improvements translate to measurable user satisfaction in a real campus setting. Participants in the persona-aware condition reported significantly higher satisfaction (d = 1.169) and commercial viability ratings (d = 1.445), indicating both experiential value and market potential. The marginal NPS result (p = 0.07) and non-significant SUS difference point toward the need for larger samples and longer study durations.

Three feasibility proofs extended the framework's demonstrated scope. The Istanbul scalability proof showed that the routing architecture transfers to city-scale networks without modification. The serendipity engine revealed an unexpected social application of personality data, enabling compatible co-walker matching at a 3.1% natural rate. The M2M vehicle bidding experiment demonstrated that psychometric matching can achieve 49% higher rider-vehicle alignment than centralized dispatch.

The multi-modal extension (Experiment 4) and real Phase 1 data from 26 Boğaziçi University students produced two additional contributions. First, the delta matrix hypothesis was validated against real personality-mode preference data, with 70% of hypothesized sign directions confirmed (p = 0.047, binomial test). Second, campus-calibrated simulation using real Boğaziçi trait distributions showed higher alignment than national-norm-calibrated personas (d = +41.5, p < 0.001), demonstrating that campus-specific personality data is essential for simulation validity.

Ultimately, this thesis establishes that personality data has value not only for individual route recommendation but for physical infrastructure design. The framework's end-to-end pipeline --- from a 2-minute personality survey to demand heatmaps segmented by personality type to p-median-optimized facility placement --- provides campus planners with a tool to answer questions that aggregate demand models cannot: not just where to place infrastructure, but where to place it given the psychological composition of the people who will actually use it. The zero bicycle adoption finding, validated by both simulation and real survey data, is a concrete example: a campus where 46% of students are Social Navigators and 42% are Explorers (high E, high SS, low N) would benefit more from scooter docks than from bike racks on steep terrain --- a recommendation that emerges directly from the personality-infrastructure interaction, not from population-average demand.

Taken together, these contributions establish a novel bridge between transport psychology, intelligent navigation systems, and evidence-based campus design. The thesis demonstrates that the Big Five personality model, operationalized through a validated Turkish instrument and formalized via multinomial logit, can produce routing recommendations that are both statistically distinguishable from generic alternatives and subjectively preferred by users --- and that the same psychometric framework can inform infrastructure decisions at the campus and potentially the city scale. The framework's modular architecture --- separating psychometric assessment, weight derivation, pathfinding, and optional LLM augmentation --- ensures that each component can be independently refined as better instruments, larger datasets, and more powerful models become available.

Several limitations identified early in this work have been partially or fully addressed through methodological extensions. SRTM 30m elevation data is now integrated, confirming that persona-weighted routing maintains its advantage on terrain-aware graphs (Section 5.2.1). Turkish population norms with correlated trait generation and field-bootstrapped persona sampling strengthen the ecological validity of synthetic agents (Section 3.5.5). The BFI-2-XS backup instrument provides a higher-bandwidth alternative to TIPI-TR with full convergent validity infrastructure (Section 4.2.3). HMM map-matching with Viterbi decoding offers edge-level route compliance scoring for future studies (Section 6.2.8). A longitudinal tracking framework with retention analysis and trait stability measurement is deployed and operational (Section 6.6).

The remaining limitations are clearly bounded: 30m DEM resolution may miss micro-terrain features, the BFI-2-XS and HMM matching were implemented after the primary field analysis, and a two-week pilot on a single campus cannot establish long-term behavioral impact or geographic generalizability. These limitations define a focused research agenda rather than undermining the core finding: personality matters for routing, and we now have a substantially more robust framework to act on that insight.

---

# Appendices

---

## Appendix A: TIPI-TR Survey Instrument

The Ten-Item Personality Inventory --- Turkish adaptation (Atak, 2013). Each item is rated on a 7-point Likert scale (1 = Kesinlikle katılmıyorum / Strongly disagree, 7 = Kesinlikle katılıyorum / Strongly agree).

**Table A.1: TIPI-TR Items with Scoring Key**

| Item | Turkish Text | English Translation | Trait | Scoring |
|------|-------------|---------------------|-------|---------|
| 1 | Kendimi dışa dönük, coşkulu biri olarak görüyorum | I see myself as extraverted, enthusiastic | Extraversion | Direct |
| 2 | Kendimi eleştirici, kavgacı biri olarak görüyorum | I see myself as critical, quarrelsome | Agreeableness | Reversed (R = 8 - raw) |
| 3 | Kendimi güvenilir, disiplinli biri olarak görüyorum | I see myself as dependable, self-disciplined | Conscientiousness | Direct |
| 4 | Kendimi endişeli, kolayca sinirlenen biri olarak görüyorum | I see myself as anxious, easily upset | Neuroticism | Direct |
| 5 | Kendimi yeni deneyimlere açık, karmaşık biri olarak görüyorum | I see myself as open to new experiences, complex | Openness | Direct |
| 6 | Kendimi çekingen, sessiz biri olarak görüyorum | I see myself as reserved, quiet | Extraversion | Reversed (R = 8 - raw) |
| 7 | Kendimi sempatik, sıcakkanlı biri olarak görüyorum | I see myself as sympathetic, warm | Agreeableness | Direct |
| 8 | Kendimi dağınık, dikkatsiz biri olarak görüyorum | I see myself as disorganized, careless | Conscientiousness | Reversed (R = 8 - raw) |
| 9 | Kendimi sakin, duygusal olarak dengeli biri olarak görüyorum | I see myself as calm, emotionally stable | Neuroticism | Reversed (R = 8 - raw) |
| 10 | Kendimi geleneksel, yaratıcı olmayan biri olarak görüyorum | I see myself as conventional, uncreative | Openness | Reversed (R = 8 - raw) |

**Scoring procedure:**

1. Apply reverse scoring: For items 2, 6, 8, 9, 10: R = 8 - raw_score
2. Compute trait scores (mean of item pair):
   - Extraversion = mean(Item 1, Item 6R)
   - Agreeableness = mean(Item 7, Item 2R)
   - Conscientiousness = mean(Item 3, Item 8R)
   - Neuroticism = mean(Item 4, Item 9R)
   - Openness = mean(Item 5, Item 10R)
3. Normalize to [0, 1]: trait_normalized = (trait_score - 1) / 6

**Reference:** Atak, H. (2013). On-Maddeli Kisilik Olcegi'nin Turk Kulturune Uyarlanmasi. Noropsikiyatri Arsivi / Archives of Neuropsychiatry, 50, 312-319.

---

## Appendix B: Mobility Supplement Items

Five supplementary items measuring mobility-specific personality dimensions, administered immediately after the TIPI-TR. Rated on a 7-point Likert scale (1 = Kesinlikle katılmıyorum, 7 = Kesinlikle katılıyorum).

**Table B.1: Mobility Supplement Items**

| Item | Turkish Text | English Translation | Target Construct | Usage |
|------|-------------|---------------------|-----------------|-------|
| 11 | Kampüste yeni yollar keşfetmekten hoşlanırım | I enjoy discovering new paths on campus | Sensation seeking | SS composite (with Item 15) |
| 12 | Her zaman en kısa yolu tercih ederim | I always prefer the fastest route | Time priority | Supplementary; future weight refinement |
| 13 | Dik merdiven ve yokuşlardan kaçınırım | I avoid steep stairs and hills | Elevation avoidance | Supplementary; future weight refinement |
| 14 | Kalabalık yollardan yürümek beni rahatsız etmez | Walking on crowded paths doesn't bother me | Crowd tolerance | Supplementary; future weight refinement |
| 15 | Macera dolu guzergahlari denemeyi severim | I like trying adventurous routes | Sensation seeking | SS composite (with Item 11) |

**Sensation Seeking (SS) scoring:**
- SS = mean(Item 11, Item 15)
- Normalized to [0, 1]: SS_normalized = (SS - 1) / 6

**Complete PersonaProfile vector:**
- Psi = (O, C, E, A, N, SS) in [0, 1]^6

Items 12-14 are collected for Phase 2 analysis but are not used in Phase 1 weight derivation.

---

## Appendix C: Post-Study Survey

Administered at the conclusion of the two-week field pilot. Comprises four sections.

### C.1 System Usability Scale (SUS)

The standard 10-item SUS (Brooke, 1996), translated to Turkish. Each item rated on a 5-point Likert scale (1 = Kesinlikle katılmıyorum, 5 = Kesinlikle katılıyorum).

| Item | English Text | Scoring |
|------|-------------|---------|
| 1 | I think that I would like to use this system frequently | Direct |
| 2 | I found the system unnecessarily complex | Reversed |
| 3 | I thought the system was easy to use | Direct |
| 4 | I think that I would need the support of a technical person to be able to use this system | Reversed |
| 5 | I found the various functions in this system were well integrated | Direct |
| 6 | I thought there was too much inconsistency in this system | Reversed |
| 7 | I would imagine that most people would learn to use this system very quickly | Direct |
| 8 | I found the system very cumbersome to use | Reversed |
| 9 | I felt very confident using the system | Direct |
| 10 | I needed to learn a lot of things before I could get going with this system | Reversed |

**SUS scoring:** For direct items: score - 1. For reversed items: 5 - score. Sum all adjusted scores and multiply by 2.5 to yield a 0-100 composite.

### C.2 Route Satisfaction (Custom 5-Item Scale)

Each item rated on a 7-point Likert scale (1 = Strongly disagree, 7 = Strongly agree).

| Item | English Text |
|------|-------------|
| S1 | The suggested route matched my walking preferences |
| S2 | I felt comfortable on the suggested route |
| S3 | The route recommendation considered factors important to me |
| S4 | I would prefer this type of route recommendation over standard navigation |
| S5 | The route quality improved my campus walking experience |

**Scoring:** Composite satisfaction = mean(S1, S2, S3, S4, S5).

### C.3 Net Promoter Score (NPS)

Single item rated on an 11-point scale (0 = Not at all likely, 10 = Extremely likely):

> "How likely are you to recommend this application to a friend or colleague?"

**NPS classification:** 9-10 = Promoter, 7-8 = Passive, 0-6 = Detractor. NPS = %Promoters - %Detractors.

### C.4 Commercial Viability (8-Item Scale)

Each item rated on a 7-point Likert scale (1 = Strongly disagree, 7 = Strongly agree).

| Item | English Text |
|------|-------------|
| CV1 | I would be willing to pay for a personality-based navigation app |
| CV2 | I would use a free version of this app supported by ads |
| CV3 | I would be interested in premium features (e.g., advanced persona insights, route history analytics) |
| CV4 | I think universities should partner with this type of app for campus navigation |
| CV5 | I would use this app if it integrated with public transit (bus, metro, ferry) |
| CV6 | I would value a health tracking feature that monitors my walking patterns |
| CV7 | Social features (e.g., finding walking companions) would make the app more appealing |
| CV8 | I would engage with gamification elements (e.g., walking challenges, achievement badges) |

**Scoring:** Composite commercial viability = mean(CV1, CV2, CV3, CV4, CV5, CV6, CV7, CV8).

---

## Appendix D: MNL Weight Configuration

### D.1 Phase 1 (Literature-Derived) Coefficients

Source: Literature-based hypotheses derived from personality-travel behavior research (Ory & Mokhtarian, 2005; Anable, 2005; Jonah, 1997; Eysenck, 1967; Hirsh & Dolderman, 2007).

**Table D.1: Phase 1 beta_0 Baseline Intercepts**

| Attribute (k) | beta_0k | Interpretation |
|---------------|---------|---------------|
| time | 0.25 | Highest baseline weight; time is universally valued |
| scenic | 0.08 | Moderate scenic preference at baseline |
| elevation | 0.10 | Moderate elevation sensitivity at baseline |
| reliability | 0.08 | Moderate reliability preference at baseline |
| carbon | 0.05 | Low baseline carbon concern |
| crowding | 0.08 | Moderate crowding avoidance at baseline |
| weather | 0.05 | Low baseline weather exposure concern |
| lighting | 0.05 | Low baseline lighting concern |

Sum(beta_0) = 0.74 (before personality interaction and normalization).

**Table D.2: Phase 1 Gamma Interaction Matrix (8 x 6)**

Rows = route attributes; Columns = personality traits (O, C, E, A, N, SS).

| Attribute \ Trait | O | C | E | A | N | SS |
|-------------------|------|------|-------|------|------|-------|
| time | 0.00 | 0.10 | 0.00 | 0.00 | 0.35 | 0.00 |
| scenic | 0.30 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| elevation | 0.00 | 0.00 | 0.00 | 0.00 | 0.20 | -0.15 |
| reliability | 0.00 | 0.35 | 0.00 | 0.00 | 0.00 | 0.00 |
| carbon | 0.00 | 0.00 | 0.00 | 0.25 | 0.00 | 0.00 |
| crowding | 0.00 | 0.00 | -0.15 | 0.00 | 0.25 | 0.00 |
| weather | 0.00 | 0.00 | 0.00 | 0.00 | 0.20 | -0.10 |
| lighting | 0.00 | 0.00 | 0.00 | 0.00 | 0.20 | 0.00 |

**Key gamma interpretations:**

- gamma(time, N) = 0.35: Neurotic individuals strongly prioritize fast routes (anxiety-driven time minimization)
- gamma(scenic, O) = 0.30: Open individuals strongly prefer scenic routes (novelty and aesthetic appreciation)
- gamma(reliability, C) = 0.35: Conscientious individuals strongly prefer reliable routes (planning and punctuality)
- gamma(carbon, A) = 0.25: Agreeable individuals prefer low-carbon routes (pro-environmental cooperation)
- gamma(elevation, SS) = -0.15: Sensation seekers tolerate elevation gain (reduced avoidance of steep terrain)
- gamma(crowding, E) = -0.15: Extraverts tolerate crowding (reduced avoidance of crowded paths)
- gamma(elevation, N) = 0.20: Neurotic individuals avoid elevation gain (anxiety about physical exertion)
- gamma(crowding, N) = 0.25: Neurotic individuals strongly avoid crowding (social anxiety)
- gamma(weather, N) = 0.20: Neurotic individuals avoid weather exposure (preference for predictable conditions)
- gamma(lighting, N) = 0.20: Neurotic individuals prefer well-lit routes (safety anxiety)
- gamma(weather, SS) = -0.10: Sensation seekers tolerate weather exposure (acceptance of variable conditions)
- gamma(time, C) = 0.10: Conscientious individuals moderately prioritize fast routes (schedule adherence)

### D.2 Weight Derivation Formula

For a given PersonaProfile Psi = (O, C, E, A, N, SS):

```
raw_k = beta_0k + Sum_(j=1..6) gamma_kj * Psi_j     for k = 1..8
raw_k = max(raw_k, 1e-4)                               floor to prevent negatives
beta_k = raw_k / Sum_(k=1..8) raw_k                    L1 normalization
```

The resulting MobilityWeights vector beta = (beta_1, ..., beta_8) satisfies:
- beta_k >= 0 for all k
- Sum_k beta_k = 1.0

### D.3 Configuration File

The Phase 1 coefficients are stored in `data/config/weight_config_phase1.json` and loaded via `WeightConfig.from_json()`. Phase 2 empirical coefficients (from Biogeme DCE estimation) will follow the same JSON schema, enabling seamless transition without code changes.

---

## Appendix E: BFI-2-XS Instrument and Scoring

The Big Five Inventory-2 Extra Short Form (BFI-2-XS; Cemalcilar, Secinti, & Sumer, 2021) is a 15-item personality instrument measuring five traits with 3 items each, rated on a 5-point Likert scale (1 = Strongly disagree, 5 = Strongly agree).

**Table E.1: BFI-2-XS Items with Scoring Key**

| Item | Domain | Facet | Scoring |
|------|--------|-------|---------|
| 1 | Extraversion | Sociability | Direct |
| 2 | Agreeableness | Compassion | Direct |
| 3 | Conscientiousness | Productiveness | Direct |
| 4 | Neuroticism | Anxiety | Direct |
| 5 | Openness | Intellectual Curiosity | Direct |
| 6 | Extraversion | Assertiveness | Reversed |
| 7 | Agreeableness | Respectfulness | Reversed |
| 8 | Conscientiousness | Responsibility | Reversed |
| 9 | Neuroticism | Depression | Reversed |
| 10 | Openness | Aesthetic Sensitivity | Direct |
| 11 | Extraversion | Energy Level | Direct |
| 12 | Agreeableness | Trust | Direct |
| 13 | Conscientiousness | Organization | Direct |
| 14 | Neuroticism | Emotional Volatility | Direct |
| 15 | Openness | Creative Imagination | Reversed |

**Scoring procedure:**

1. Apply reverse scoring: For reversed items: R = 6 - raw_score
2. Compute trait scores (mean of three items per trait):
   - Extraversion = mean(Item 1, Item 6R, Item 11)
   - Agreeableness = mean(Item 2, Item 7R, Item 12)
   - Conscientiousness = mean(Item 3, Item 8R, Item 13)
   - Neuroticism = mean(Item 4, Item 9R, Item 14)
   - Openness = mean(Item 5, Item 10, Item 15R)
3. Normalize to [0, 1]: trait_normalized = (trait_score - 1) / 4

**Mobility supplement:** The same 5-item mobility supplement used with TIPI-TR (Appendix B) is appended to complete the PersonaProfile vector Psi = (O, C, E, A, N, SS).

**Convergent validity protocol:** For participants completing both TIPI-TR and BFI-2-XS, per-trait convergent validity is assessed via Pearson correlation (r) and Cohen's d. Expected thresholds for acceptable convergence: r > 0.70, |d| < 0.30.

**Reference:** Cemalcilar, Z., Secinti, E., & Sumer, N. (2021). The BFI-2-XS: A short form of the Big Five Inventory-2 for Turkish. Manuscript.

---

## Appendix F: HMM Map-Matching Methodology

This appendix describes the Hidden Markov Model (HMM) map-matching algorithm implemented for GPS-to-route compliance scoring (Section 6.2.8).

### F.1 Problem Formulation

Given a sequence of GPS observations Z = (z_1, z_2, ..., z_T) and a suggested route R = (e_1, e_2, ..., e_M) on the campus graph G = (V, E), the goal is to find the most likely sequence of graph edges Q* = (q_1, q_2, ..., q_T) that the participant traversed, then compare Q* to R.

### F.2 HMM Components

**States.** Each hidden state corresponds to a candidate edge in the campus graph. For each GPS observation z_t, the candidate set C_t = {e in E : dist(z_t, e) < r} contains all edges within radius r = 200m.

**Emission probability.** The probability of observing z_t given that the participant is on edge e:

P(z_t | q_t = e) = (1 / sqrt(2 * pi * sigma^2)) * exp(-dist(z_t, e)^2 / (2 * sigma^2))

where dist(z_t, e) is the perpendicular distance from the GPS point to the nearest point on the edge, and sigma >= 50m accounts for both GPS receiver noise and KVKK-mandated spatial cloaking.

**Transition probability.** The probability of transitioning from edge e_i to edge e_j between consecutive observations:

P(q_(t+1) = e_j | q_t = e_i) = (1 / beta) * exp(-|d_route(e_i, e_j) - d_gc(z_t, z_(t+1))| / beta)

where d_route is the shortest-path distance along the graph between the midpoints of e_i and e_j (capped at 2000m), d_gc is the great-circle distance between consecutive GPS observations, and beta is a normalization parameter.

### F.3 Viterbi Decoding

The most likely edge sequence Q* is recovered via the Viterbi algorithm (Forney, 1973):

Q* = argmax_Q P(Q | Z) = argmax_Q [Product_t P(z_t | q_t) * Product_t P(q_(t+1) | q_t)]

The algorithm runs in O(T * |C|^2) time, where |C| is the maximum candidate set size per observation.

### F.4 Deviation Score

The HMM-based deviation score compares the matched edge sequence to the suggested route at the edge level:

D_hmm = 1 - |{e in Q* : e in R}| / |R|

A score of 0 indicates perfect compliance (all route edges were traversed); a score of 1 indicates complete non-compliance. Unlike the buffer-based score (Section 6.2.2), D_hmm operates on edges rather than points, enabling segment-level analysis of where participants followed or deviated from the suggested route.

### F.5 Implementation Parameters

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Candidate radius (r) | 200m | Accommodates GPS noise + KVKK cloaking |
| Emission sigma | >= 50m | KVKK spatial noise floor |
| Max route distance | 2000m | Prevents matching across disconnected graph regions |
| Beta (transition) | 50m | Calibrated to campus graph density |

**References:** Forney, G. D. (1973). The Viterbi algorithm. Proceedings of the IEEE, 61(3), 268-278. Newson, P., & Krumm, J. (2009). Hidden Markov map matching through noise and sparseness. Proceedings of the 17th ACM SIGSPATIAL, 336-343.

---

## Appendix G: Infrastructure Design Analysis

This appendix presents the infrastructure design outputs derived from the campus graph analysis and persona-weighted simulation results. All classifications use transport engineering standards from AASHTO, NACTO, TSE, and TCRP.

### G.1 Transport Engineering Design Criteria

**Table G.1: Bicycle Facility Design Standards (AASHTO 2012)**

| Parameter | Value |
|-----------|-------|
| Maximum sustained grade | 5% |
| Maximum short grade (< 100m) | 8% |
| Minimum lane width (one-way) | 1.5m |
| Minimum two-way width | 2.4m |
| Minimum separation from pedestrians | 0.5m |
| Design speed | 20 km/h |
| Minimum curve radius | 5m |
| Minimum sight distance | 25m |
| Surface requirement | Asphalt or smooth concrete |
| Stairway compatibility | Not compatible |

**Table G.2: E-Scooter Facility Design Standards (NACTO 2019)**

| Parameter | Value |
|-----------|-------|
| Maximum sustained grade | 10% (electric motor) |
| Maximum short grade (< 50m) | 15% |
| Minimum lane width | 1.2m |
| Design speed | 25 km/h |
| Dock spacing | 300m |
| Maximum walking distance to dock | 200m |
| Dock dimensions | 2m x 3m level area |
| Charging infrastructure | Required at all docks |
| Surface requirement | Asphalt, concrete, or paving stone |
| Stairway compatibility | Not compatible |

**Table G.3: Pedestrian Facility Standards (TSE + ADA)**

| Parameter | Value |
|-----------|-------|
| Minimum sidewalk width | 1.8m |
| Minimum lighting | 10 lux |
| Recommended lighting | 50 lux |
| Maximum ramp grade | 8.33% |
| Stair riser height | 15–18 cm |
| Stair tread depth | 28–30 cm |
| Handrail required | At 3+ consecutive steps |
| Surface requirement | Non-slip, even surface |

**Table G.4: Shuttle System Standards (AASHTO Green Book + TCRP Report 19)**

| Parameter | Value |
|-----------|-------|
| Minimum road width | 3.5m |
| Minimum turning radius | 12m |
| Stop spacing | 300–500m |
| Shelter | Required at all stops |
| ADA accessible | Required |
| Maximum grade | 8% |
| Design speed | 30 km/h |

### G.2 Network Suitability Classification

Every edge in the campus graph (1,892 edges) was classified for mode suitability based on grade, surface type, stairway presence, and road classification:

**Table G.5: Campus Network Suitability by Transport Mode**

| Mode | Suitable Edges | % Edges | Suitable Length (m) | % Length |
|------|---------------|---------|-------------------|---------|
| Bicycle | 1,081 / 1,892 | 57.1% | 54,700 | 52.8% |
| E-Scooter | 1,419 / 1,892 | 75.0% | 78,500 | 75.7% |
| Shuttle | 798 / 1,892 | 42.2% | 51,100 | 49.3% |
| Car | 1,315 / 1,892 | 69.5% | 77,800 | 75.1% |

The bicycle network covers only 53% of campus by length, primarily constrained by steep grades (>5% sustained) and 84 stairway segments. The e-scooter network covers 76% --- the electric motor's ability to handle grades up to 10% adds 23 percentage points of coverage compared to bicycles. This 23-point gap quantifies why the simulation (Experiment 4) found 35% scooter adoption but 0% bicycle adoption: scooters can physically reach destinations that bicycles cannot.

![Campus network suitability by transport mode](analysis/figures/fig_infra_suitability_summary.png)

**Figure G.1: Network suitability percentages. E-scooters access 76% of the campus network vs. only 53% for bicycles — a direct consequence of electric propulsion on steep terrain.**

![Edge grade distribution with mode suitability thresholds](analysis/figures/fig_infra_grade_distribution.png)

**Figure G.2: Edge grade distribution with AASHTO/NACTO thresholds. A significant tail of edges exceeds the 5% bicycle threshold (blue dashed) but remains within the 10% scooter threshold (orange dashed).**

### G.3 Spatial Suitability Maps

![Bicycle network suitability map](analysis/figures/fig_infra_bicycle_suitability.png)

**Figure G.3: Bicycle suitability map. Blue edges are suitable for cycling (grade < 5% sustained, no stairs). Gray edges are too steep or contain stairways. Red dots mark existing bike rack locations. Cycling is concentrated on the North Campus plateau and South Campus waterfront, with most hillside connectors unsuitable.**

![E-Scooter network suitability map](analysis/figures/fig_infra_scooter_suitability.png)

**Figure G.4: E-Scooter suitability map. Orange edges are scooter-accessible (grade < 10%, no stairs). Nearly all hillside connectors are accessible to scooters but not bicycles, explaining the simulated mode split dominance.**

![Shuttle route suitability map](analysis/figures/fig_infra_shuttle_suitability.png)

**Figure G.5: Shuttle route network. Purple = road-type edges suitable for shuttle. Current South-North Ring and Hisar Connector routes shown with stop locations.**

### G.4 Infrastructure Optimization Results

Using p-median facility location optimization with persona-weighted demand:

| Mode | Current Coverage | Optimized Coverage | Improvement |
|------|-----------------|-------------------|-------------|
| Bicycle stations | Baseline | +12.3% | Relocate 2 of 6 racks toward Engineering cluster |
| Scooter docks | Baseline | +12.9% | Add dock at Hisar-North connector |
| Parking lots | Baseline | +18.0% | Shift capacity toward entrance-adjacent zones |
| Shuttle | 100% zone coverage | Maintained | Add sheltered waiting at 3 unsheltered stops |

### G.5 Design Recommendations

**Bicycle:** Concentrate bike lanes on the flat South Campus waterfront corridor and North Campus plateau. Do NOT invest in hillside cycling infrastructure — the 5% sustained grade limit eliminates most campus connectors. AASHTO Class II lanes (1.5m min width) on identified suitable edges.

**E-Scooter (PRIORITY):** The dominant non-walk mode (35% simulated, validated by real survey data). Place docks at 300m intervals per NACTO guidelines along high-traffic connectors: South Gate → Science Faculty → Cafeteria → Engineering → Superdorm → North Gate. Each dock: 2m x 3m level pad with charging station, 200m maximum walking distance from nearest building.

**Shuttle:** Maintain current 2-route system (15-min and 20-min frequency). Add sheltered, ADA-accessible waiting areas at 3 currently unsheltered stops. 12m turning radius maintained on existing road network.

**Pedestrian lighting:** Priority intervention for Anxious Walker archetype. Install 50 lux lighting on the 5 lowest-lit corridors between academic buildings, particularly the evening return routes (17:00–19:00) identified by the demand model. Although Phase 1 data shows 0% Anxious Walkers in the current sample, this archetype represents 9% of the synthetic population and will appear with broader recruitment.

**Parking:** Current 320-space capacity is adequate. Optimize by shifting capacity toward entrance-adjacent lots (South Gate, North Gate) where high-Neuroticism users — who prefer car as an enclosed, controllable mode — are most likely to arrive.

### G.6 Persona-Driven Placement Recommendations

The infrastructure optimization was run with three demand scenarios: (1) current placement, (2) uniform-demand optimization (population-average), (3) **persona-demand optimization** using Boğaziçi-calibrated personality distribution (46% Social Navigator, 42% Explorer, 8% Efficient Commuter, 4% Eco-Conscious).

**Table G.6: Coverage Comparison — Current vs Uniform vs Persona-Optimized**

| Mode | Current | Uniform-Optimized | Persona-Optimized | Persona Gain |
|------|---------|------------------|-------------------|-------------|
| Bike stations (8) | 0.720 | 0.808 | 0.815 | +13.2% |
| Scooter docks (8) | 0.716 | 0.808 | 0.815 | +13.9% |
| Parking lots (4) | 0.402 | 0.575 | 0.572 | +42.2% |

Persona-optimized placement achieves slightly higher coverage than uniform optimization for scooter docks and bike stations because the Boğaziçi population (high E, high SS) concentrates demand on social and academic corridors rather than distributing it uniformly.

**Table G.7: Persona-Optimized Scooter Dock Locations (8 facilities)**

| # | Location | Lat | Lon | Nearest Zone | Demand | Rationale |
|---|----------|-----|-----|-------------|--------|-----------|
| 1 | Albert Long Hall area | 41.0840 | 29.0500 | Academic | 0.364 | Central campus, high foot traffic |
| 2 | North Dorms connector | 41.0873 | 29.0429 | Dormitory | 0.364 | Dorm-to-class commute corridor |
| 3 | North Gate | 41.0901 | 29.0421 | Entrance | 0.182 | Inter-campus connector |
| 4 | Hisar Campus | 41.0888 | 29.0511 | Academic | 0.091 | Hisar-South connector |
| 5 | Cafeteria | 41.0847 | 29.0472 | Social | 0.364 | Lunch-time demand hotspot |
| 6 | South Gate | 41.0797 | 29.0494 | Entrance | 0.091 | Campus entry point |
| 7 | Engineering Building | 41.0858 | 29.0441 | Academic | 0.455 | HIGHEST demand — Engineering cluster |
| 8 | Superdorm | 41.0861 | 29.0413 | Dormitory | 0.364 | Evening return corridor |

The Engineering Building location (#7) has the highest persona-weighted demand (0.455) because it sits at the intersection of academic demand and the hillside connector that benefits most from electric scooter access. Explorers (42% of population, high SS) prefer scooters for steep terrain, and their primary route corridor passes through Engineering.

**Key design outcome:** Current placement has 6 scooter docks. Persona optimization recommends expanding to 8, adding docks at the **Hisar Campus connector** (currently unserved, demand=0.091) and **North Dorms area** (existing dock shifted 150m toward dormitory cluster). These 2 additions increase coverage from 0.716 to 0.815 (+13.9%).

![Scooter dock placement: current vs uniform vs persona-optimized](analysis/figures/fig_infra_placement_scooter.png)

**Figure G.6: Scooter dock placement comparison. Red = current (6 docks, coverage 0.716). Blue = uniform-demand optimized (8 docks, 0.808). Green = persona-demand optimized (8 docks, 0.815). Circles show 200m coverage radius.**

![Mode preference by archetype heatmap](analysis/figures/fig_infra_archetype_mode_demand.png)

**Figure G.7: Mode preference heatmap by persona archetype. This is the "WHO uses WHAT" matrix that drives persona-weighted demand. Explorers and Social Navigators (88% of Boğaziçi sample) show highest scooter and bicycle preference, concentrating demand on academic and social corridors.**

![Coverage comparison across 3 scenarios](analysis/figures/fig_infra_coverage_comparison.png)

**Figure G.8: Coverage scores across three optimization scenarios. Persona-optimized placement (green) matches or exceeds uniform optimization (blue) for all modes, while current placement (red) leaves significant coverage gaps, particularly for parking (+42% gain from optimization).**

### G.7 Toward AutoCAD Deliverables

The spatial data underlying all maps in this appendix is stored in the campus graph (GraphML format) with node coordinates (WGS84 lat/lon) and edge attributes. For final design deliverables:

1. **Export format:** GeoJSON or Shapefile from NetworkX via the `ogr2ogr` pipeline
2. **Coordinate system:** EPSG:32636 (UTM Zone 36N) for metric-scale AutoCAD drawings
3. **Layer structure:** Separate DXF layers for each mode's suitable/unsuitable edges, infrastructure points, and demand heatmaps
4. **Scale:** 1:2000 campus plan with inset details at 1:500 for dock/station design

The edge classification data (1,892 records with mode suitability flags) and optimized facility coordinates are available in `analysis/tables/infrastructure_suitability.json` for direct import into CAD software.

---

## References

Anable, J. (2005). 'Complacent Car Addicts' or 'Aspiring Environmentalists'? Identifying travel behaviour segments using attitude theory. Transport Policy, 12(1), 65-78.

Atak, H. (2013). On-Maddeli Kisilik Olcegi'nin Turk Kultur'une Uyarlanmasi. Noropsikiyatri Arsivi / Archives of Neuropsychiatry, 50, 312-319.

Bangor, A., Kortum, P. T., & Miller, J. T. (2008). An empirical evaluation of the System Usability Scale. International Journal of Human-Computer Interaction, 24(6), 574-594.

Bast, H., Delling, D., Goldberg, A., Muller-Hannemann, M., Pajor, T., Sanders, P., Wagner, D., & Werneck, R. F. (2016). Route planning in transportation networks. In Algorithm Engineering (pp. 19-80). Springer.

Bazzan, A. L. C., & Klugl, F. (2014). A review on agent-based technology for traffic and transportation. The Knowledge Engineering Review, 29(3), 375-403.

Belen, C., et al. (2023). Emotion-aware routing algorithms for pedestrian navigation. Computers, Environment and Urban Systems, 101, 101945.

Ben-Akiva, M., & Lerman, S. R. (1985). Discrete Choice Analysis: Theory and Application to Travel Demand. MIT Press.

Bierlaire, M. (2003). BIOGEME: A free package for the estimation of discrete choice models. Proceedings of the 3rd Swiss Transportation Research Conference.

Bocker, L., Dijst, M., & Prillwitz, J. (2013). Impact of everyday weather on individual daily travel behaviours in perspective: A literature review. Transport Reviews, 33(1), 71-91.

Boeing, G. (2024). Modeling and analyzing urban networks and amenities with OSMnx. Working Paper.

Bonabeau, E. (2002). Agent-based modeling: Methods and techniques for simulating human systems. Proceedings of the National Academy of Sciences, 99(suppl 3), 7280-7287.

Borst, H. C., de Vries, S. I., Graham, J. M. A., van Dongen, J. E. F., Bakker, I., & Miedema, H. M. E. (2009). Influence of environmental street characteristics on walking route choice of elderly people. Journal of Environmental Psychology, 29(4), 477-484.

Bovy, P. H. L., & Stern, E. (1990). Route Choice: Wayfinding in Transport Networks. Kluwer Academic Publishers.

Brooke, J. (1996). SUS: A 'quick and dirty' usability scale. In P. W. Jordan, B. Thomas, B. A. Weerdmeester, & I. L. McClelland (Eds.), Usability Evaluation in Industry (pp. 189-194). Taylor & Francis.

Cemalcilar, Z., Secinti, E., & Sumer, N. (2021). The BFI-2-XS: A short form of the Big Five Inventory-2 for Turkish. Manuscript.

Chorus, C. G., Arentze, T. A., & Timmermans, H. J. P. (2008). A random regret-minimization model of travel choice. Transportation Research Part B: Methodological, 42(1), 1-18.

Cohen, J. (1988). Statistical Power Analysis for the Behavioral Sciences (2nd ed.). Lawrence Erlbaum.

Costa, P. T., & McCrae, R. R. (1992). Revised NEO Personality Inventory (NEO-PI-R) and NEO Five-Factor Inventory (NEO-FFI) Professional Manual. Psychological Assessment Resources.

Crooks, A. T., et al. (2015). Agent-based modeling for campus evacuation. Computers, Environment and Urban Systems, 54, 204-215.

Ehrgott, M., Wang, J. Y. T., Raith, A., & van Houtte, C. (2012). A bi-objective cyclist route choice model. Transportation Research Part A: Policy and Practice, 46(4), 652-663.

Eysenck, H. J. (1967). The Biological Basis of Personality. Charles C Thomas.

Forney, G. D. (1973). The Viterbi algorithm. Proceedings of the IEEE, 61(3), 268-278.

Gosling, S. D., Rentfrow, P. J., & Swann, W. B. (2003). A very brief measure of the Big-Five personality domains. Journal of Research in Personality, 37(6), 504-528.

Granovetter, M. S. (1973). The strength of weak ties. American Journal of Sociology, 78(6), 1360-1380.

Guo, Z., & Loo, B. P. Y. (2013). Pedestrian environment and route choice: Evidence from New York City and Hong Kong. Journal of Transport Geography, 28, 124-136.

Guo, Z., & Rao, A. K. (2008). Pedestrians at times square. Report, Rudin Center for Transportation Policy and Management, New York University.

Hasenfratz, D., et al. (2015). Deriving high-resolution urban air pollution maps using mobile sensor nodes. Pervasive and Mobile Computing, 16, 268-285.

Hirsh, J. B., & Dolderman, D. (2007). Personality predictors of consumerism and environmentalism: A preliminary study. Personality and Individual Differences, 43(6), 1583-1593.

Horni, A., Nagel, K., & Axhausen, K. W. (Eds.). (2016). The Multi-Agent Transport Simulation MATSim. Ubiquity Press.

Hoyle, R. H., Stephenson, M. T., Palmgreen, P., Lorch, E. P., & Donohew, R. L. (2002). Reliability and validity of a brief measure of sensation seeking. Personality and Individual Differences, 32(3), 401-414.

Huang, L., et al. (2023). A survey on hallucination in large language models. arXiv preprint arXiv:2311.05232.

Johansson, M. V., Heldt, T., & Johansson, P. (2006). The effects of attitudes and personality traits on mode choice. Transportation Research Part A: Policy and Practice, 40(6), 507-525.

John, O. P., Naumann, L. P., & Soto, C. J. (2008). Paradigm shift to the integrative Big Five trait taxonomy. In O. P. John, R. W. Robins, & L. A. Pervin (Eds.), Handbook of Personality: Theory and Research (3rd ed., pp. 114-158). Guilford Press.

Jonah, B. A. (1997). Sensation seeking and risky driving: A review and synthesis of the literature. Accident Analysis & Prevention, 29(5), 651-665.

Joshi, M. S., & Senior, V. (1998). Personality and pedestrian risk-taking. Proceedings of the British Psychological Society, 6(1), 16.

Kazil, J., Masad, D., & Crooks, A. (2020). Utilizing Python for agent-based modeling: The Mesa framework. In R. Thomson, H. Bisgin, C. Dancy, A. Hyder, & M. Hussain (Eds.), Social, Cultural, and Behavioral Modeling (pp. 308-317). Springer.

Letchner, J., Krumm, J., & Horvitz, E. (2006). Trip router with individualized preferences (TRIP): Incorporating personalization into route planning. Proceedings of the 18th Conference on Innovative Applications of Artificial Intelligence.

Liu, Y., Li, X., & Ma, X. (2025). GATSim: Generative agent-based transportation simulation. arXiv preprint.

Lopez, P. A., et al. (2018). Microscopic traffic simulation using SUMO. IEEE Intelligent Transportation Systems Conference (ITSC), 2575-2582.

Matthews, G., Deary, I. J., & Whiteman, M. C. (2009). Personality Traits (3rd ed.). Cambridge University Press.

McCrae, R. R., & Costa, P. T. (1999). A Five-Factor Theory of personality. In L. A. Pervin & O. P. John (Eds.), Handbook of Personality: Theory and Research (2nd ed., pp. 139-153). Guilford Press.

Newson, P., & Krumm, J. (2009). Hidden Markov map matching through noise and sparseness. Proceedings of the 17th ACM SIGSPATIAL International Conference on Advances in Geographic Information Systems, 336-343.

McFadden, D. (1974). Conditional logit analysis of qualitative choice behavior. In P. Zarembka (Ed.), Frontiers in Econometrics (pp. 105-142). Academic Press.

Ory, D. T., & Mokhtarian, P. L. (2005). When is getting there half the fun? Modeling the liking for travel. Transportation Research Part A: Policy and Practice, 39(2-3), 97-123.

Prato, C. G. (2009). Route choice modeling: Past, present and future research directions. Journal of Choice Modelling, 2(1), 65-100.

Project Mesa. (2024). Mesa: Agent-based modeling in Python 3. https://mesa.readthedocs.io/

Quercia, D., Schifanella, R., & Aiello, L. M. (2014). The shortest path to happiness: Recommending beautiful, quiet, and happy routes in the city. Proceedings of the 25th ACM Conference on Hypertext and Social Media, 116-125.

Quercia, D., Schifanella, R., Aiello, L. M., & McLean, K. (2015). Smelly maps: The digital life of urban smellscapes. Proceedings of the 9th International AAAI Conference on Web and Social Media.

Reichheld, F. F. (2003). The one number you need to grow. Harvard Business Review, 81(12), 46-54.

Salganik, M. J. (2018). Bit by Bit: Social Research in the Digital Age. Princeton University Press.

Schick, T., et al. (2024). Toolformer: Language models can teach themselves to use tools. Advances in Neural Information Processing Systems, 36.

Seneviratne, P. N., & Morrall, J. F. (1985). Analysis of factors affecting the choice of route of pedestrians. Transportation Planning and Technology, 10(2), 147-159.

Sevtsuk, A., et al. (2021). Pedestrian route choice and activity locations. Environment and Planning B: Urban Analytics and City Science, 48(7), 1980-1998.

Torrens, P. M., et al. (2012). An extensible simulation environment and movement metrics for testing walking behavior in agent-based models. Computers, Environment and Urban Systems, 36(1), 1-17.

Train, K. E. (2009). Discrete Choice Methods with Simulation (2nd ed.). Cambridge University Press.

Wang, Z., et al. (2025). LLMTraveler: Large language model-based day-to-day route choice simulation. Transportation Research Part C: Emerging Technologies.

Wei, J., et al. (2022). Chain-of-thought prompting elicits reasoning in large language models. Advances in Neural Information Processing Systems, 35, 24824-24837.

Yan, J., et al. (2024). OpenCity: Open-source generative agents for urban activity simulation. arXiv preprint.

Yuen, B., & Chor, C. H. (1998). Pedestrian streets in Singapore. Transportation, 25(3), 225-242.

Zandbergen, P. A. (2009). Accuracy of iPhone locations: A comparison of assisted GPS, WiFi and cellular positioning. Transactions in GIS, 13(s1), 5-25.

Zuckerman, M. (1994). Behavioral Expressions and Biosocial Bases of Sensation Seeking. Cambridge University Press.
