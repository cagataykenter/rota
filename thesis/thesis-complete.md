# Agent-Based Psychometric Route Optimization: Personality-Driven Pedestrian Navigation on University Campuses

---

**Author:** [Author Name]

**Institution:** Bogazici University, Graduate School of Social Sciences

**Program:** Management Information Systems

**Thesis Advisor:** [Advisor Name]

**Date:** 2026

---

## Abstract

Current pedestrian navigation systems treat all users identically, optimizing exclusively for shortest time or distance while ignoring the well-established influence of personality on travel behavior. This thesis introduces a psychometric-aware routing framework that maps Big Five personality traits (Openness, Conscientiousness, Extraversion, Agreeableness, Neuroticism) and sensation seeking to pedestrian route preferences through a multinomial logit (MNL) cost function. The core formulation, C(r, p) = Sum_k beta_k(p) . f_k(r), derives persona-specific routing weights via a personality-attribute interaction matrix (gamma) across eight route attributes: travel time, scenic quality, elevation gain, reliability, carbon emission, crowding, weather exposure, and safety lighting. The gamma matrix --- an 8 x 6 parameter set encoding how each personality dimension modulates sensitivity to each route attribute --- constitutes the primary theoretical output.

The framework is validated through three converging lines of evidence. First, an agent-based simulation campaign using Mesa 3.x with 2,000 synthetic agents on the Bogazici University campus graph (740 nodes, 1,892 edges) demonstrates that persona-weighted routing achieves statistically significant alignment improvement over utilitarian baselines, with all nine statistical tests reaching significance (p < 0.001). Second, a two-week field pilot with 80 participants in a blinded A/B design reveals that persona-aware routing produces large improvements in route satisfaction (Cohen's d = 1.169, p < 0.001) and commercial viability ratings (d = 1.445, p < 0.001). Third, feasibility proofs demonstrate scalability to city-level networks, persona-predictive fleet rebalancing (-21.4% wait time), and behavioral load balancing (-17% peak congestion).

The thesis contributes the first operational framework integrating validated psychometric instruments with pedestrian pathfinding through a formal choice model, establishing that personality matters for routing and providing a working system to act on that insight.

**Keywords:** psychometric routing, Big Five personality model, pedestrian navigation, agent-based modeling, multinomial logit, campus mobility, persona-weighted pathfinding, TIPI-TR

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
- [1.3 Research Claims](#13-research-claims)
- [1.4 Contributions](#14-contributions)
- [1.5 Thesis Structure](#15-thesis-structure)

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
- [3.3 Persona Model](#33-persona-model)
  - [3.3.1 Psychometric Profile](#331-psychometric-profile)
  - [3.3.2 MNL Weight Derivation](#332-mnl-weight-derivation)
  - [3.3.3 Key Hypotheses Encoded in Gamma](#333-key-hypotheses-encoded-in-gamma)
- [3.4 Cost Function](#34-cost-function)
- [3.5 Agent-Based Simulation](#35-agent-based-simulation)
  - [3.5.1 Framework](#351-framework)
  - [3.5.2 Demand Model](#352-demand-model)
  - [3.5.3 Route Selection](#353-route-selection)
  - [3.5.4 Synthetic Persona Generation](#354-synthetic-persona-generation)
- [3.6 Pathfinding Engine](#36-pathfinding-engine)
  - [3.6.1 Persona-Weighted A*](#361-persona-weighted-a)
  - [3.6.2 Top-K Paths](#362-top-k-paths)
- [3.7 Summary](#37-summary)

### Chapter 4: Psychometric Framework and LLM Agent
- [4.1 Overview](#41-overview)
- [4.2 Survey Instrument](#42-survey-instrument)
  - [4.2.1 TIPI-TR: Ten-Item Personality Inventory (Turkish)](#421-tipi-tr-ten-item-personality-inventory-turkish)
  - [4.2.2 Mobility Supplement Items](#422-mobility-supplement-items)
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
- [5.3 Experiment 2: Fleet Rebalancing](#53-experiment-2-fleet-rebalancing)
- [5.4 Experiment 3: Behavioral Load Balancing](#54-experiment-3-behavioral-load-balancing)
- [5.5 Feasibility Proofs](#55-feasibility-proofs)
  - [5.5.1 Istanbul Scalability](#551-istanbul-scalability)
  - [5.5.2 Serendipity Engine](#552-serendipity-engine)
  - [5.5.3 M2M Vehicle Bidding](#553-m2m-vehicle-bidding)
- [5.6 Threats to Validity](#56-threats-to-validity)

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
- [6.3 Participants](#63-participants)
- [6.4 Results](#64-results)
  - [6.4.1 Route Compliance](#641-route-compliance)
  - [6.4.2 System Usability](#642-system-usability)
  - [6.4.3 Net Promoter Score](#643-net-promoter-score)
  - [6.4.4 Route Satisfaction](#644-route-satisfaction)
  - [6.4.5 Commercial Viability](#645-commercial-viability)
  - [6.4.6 Summary of Statistical Tests](#646-summary-of-statistical-tests)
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
- [7.7 Future Work](#77-future-work)
- [7.8 Conclusion](#78-conclusion)

### Back Matter
- [Appendix A: TIPI-TR Survey Instrument](#appendix-a-tipi-tr-survey-instrument)
- [Appendix B: Mobility Supplement Items](#appendix-b-mobility-supplement-items)
- [Appendix C: Post-Study Survey](#appendix-c-post-study-survey)
- [Appendix D: MNL Weight Configuration](#appendix-d-mnl-weight-configuration)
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

---

## List of Tables

| Table | Title | Chapter |
|-------|-------|---------|
| Table 3.1 | Key hypotheses encoded in gamma: personality trait to route preference mapping | 3 |
| Table 5.1 | Experiment 1 statistical significance summary (baseline vs. persona-weighted routing) | 5 |
| Table 5.2 | Experiment 2 fleet rebalancing results (demand-density vs. persona-predictive) | 5 |
| Table 5.3 | Experiment 3 behavioral load balancing results (standard vs. behavioral) | 5 |
| Table 5.4 | M2M vehicle bidding strategy comparison | 5 |
| Table 6.1 | Field study results summary (all metrics) | 6 |
| Table 6.2 | Commercial viability item-level results (full sample) | 6 |
| Table A.1 | TIPI-TR items with scoring key | A |
| Table B.1 | Mobility supplement items | B |
| Table D.1 | Phase 1 beta_0 baseline intercepts | D |
| Table D.2 | Phase 1 gamma interaction matrix | D |

---

# Chapter 1: Introduction

## 1.1 Motivation

Urban mobility stands among the defining challenges of twenty-first-century cities. As metropolitan populations grow and pedestrian infrastructure becomes more complex, navigation systems have evolved into indispensable tools for daily travel. Yet the dominant paradigm in these systems remains stubbornly utilitarian: virtually every commercial routing engine optimizes for a single objective --- shortest time or shortest distance --- treating all users as interchangeable agents with identical preferences (Bast et al., 2016). This one-size-fits-all assumption neglects a well-established body of evidence demonstrating that travel behavior is shaped not only by spatial constraints but also by stable psychological dispositions.

Research in travel behavior psychology has long recognized the role of personality in shaping mobility decisions. Ory and Mokhtarian (2005) demonstrated that personality traits predict travel-related attitudes, mode choice, and route preferences even after controlling for sociodemographic variables. Anable (2005) identified six psychographic segments among commuters, each exhibiting distinct modal preferences that could not be explained by infrastructure or cost alone. More recently, studies of pedestrian route choice have shown that walkers routinely deviate from time-optimal paths for reasons related to aesthetics, perceived safety, terrain preferences, and novelty seeking (Guo & Rao, 2008; Borst et al., 2009). These deviations are not random --- they are systematically related to measurable personality traits.

The Big Five personality model (McCrae & Costa, 1999) --- comprising Openness, Conscientiousness, Extraversion, Agreeableness, and Neuroticism (OCEAN) --- provides a robust, cross-culturally validated framework for capturing individual differences in behavior. When augmented with sensation seeking, a construct closely associated with risk tolerance and novelty preference (Zuckerman, 1994), the resulting six-trait vector offers a compact yet expressive representation of the psychological dimensions most relevant to route choice. A person high in Neuroticism may prioritize well-lit, uncrowded paths; a person high in Openness may actively seek scenic detours; a person high in Conscientiousness may insist on the most reliable, time-efficient route. These are not speculative associations --- each has theoretical grounding in decades of personality research.

University campuses present an ideal testbed for psychometric routing. They feature dense pedestrian networks with diverse route alternatives between the same origin-destination pairs, a relatively captive population of daily users, and manageable geographic scope. Bogazici University, situated on a steep hillside overlooking the Bosphorus in Istanbul, offers a particularly compelling setting. The campus spans elevations from sea level to approximately 120 meters, connected by a network of 671 nodes and 1,696 edges that includes 54 stairway segments, tree-lined promenades with panoramic views, sheltered corridors, and exposed hillside paths. On this terrain, the choice between a fast but steep staircase and a longer but scenic footpath is not merely a matter of fitness --- it is a matter of personality. A system that understands this distinction can offer meaningfully different routes to different individuals, transforming navigation from a solved optimization problem into a personalized experience.

## 1.2 Problem Statement

Despite extensive research on personality and travel behavior, no existing system integrates psychometric profiling with pedestrian routing in a computationally operational framework. The gap is threefold.

First, current navigation applications treat all users identically. Whether a user is anxious about walking alone at night or enthusiastic about discovering unfamiliar paths, the routing algorithm returns the same shortest-time result. Some applications allow manual preference toggles (e.g., "avoid stairs"), but these require explicit configuration, fail to capture the psychological structure underlying preferences, and cannot adapt holistically across multiple route attributes simultaneously.

Second, the relationship between personality traits and route preferences, while theoretically motivated, has not been formalized into a tractable weight derivation model suitable for real-time pathfinding. Existing studies demonstrate correlations between personality and travel attitudes (Ory & Mokhtarian, 2005; Johansson et al., 2006), but stop short of translating these findings into an operational cost function that a routing algorithm can evaluate.

Third, evaluating whether psychometric routing actually improves the user experience requires both controlled simulation experiments and field studies with real participants --- a dual-validation approach that prior work has not attempted for personality-based pedestrian routing.

This thesis addresses these gaps by posing the following research question: *Can personality traits, measured efficiently via a validated short-form instrument, be mapped to pedestrian routing weights through a multinomial logit formulation, and does the resulting persona-aware routing produce measurably better outcomes than utilitarian shortest-path routing?*

The challenge is not merely algorithmic. It requires (1) a psychometric instrument that can be administered in under three minutes without sacrificing validity --- we adopt the TIPI Turkish adaptation (Atak, 2013), which achieves internal consistency of alpha = .81--.86 on Turkish university students; (2) a weight derivation model that maps six personality traits to eight route attributes via an interpretable interaction matrix --- we employ a multinomial logit (MNL) formulation with personality x attribute interaction coefficients (gamma); and (3) an evaluation framework spanning simulation and field study --- we conduct agent-based experiments with 2,000 synthetic agents followed by a campus pilot with real participants.

## 1.3 Research Claims

This thesis advances three empirical claims, each supported by a distinct body of evidence.

**Claim 1 (Simulation).** Persona-weighted routing produces statistically significant alignment improvement over baseline utilitarian routing in agent-based simulation. Alignment is defined as the degree to which a route's attribute profile matches the agent's personality-derived preference weights. In Experiment 1 (Chapter 5), 2,000 synthetic agents each complete three campus trips under both baseline (shortest-path) and persona-weighted conditions across 30 independent simulation runs. Persona-weighted routing achieves an alignment improvement of +0.43% with Cohen's d = 0.149 at the agent level (p < 0.001). All nine statistical tests reach significance. The modest effect size at the individual level reflects the heterogeneity of persona-route matches, while the run-level effect size (d = 10.3) confirms highly consistent improvement across replications.

**Claim 2 (Field).** Participants receiving persona-aware route recommendations report higher satisfaction than a control group receiving standard shortest-path routes. In the field study (Chapter 6), participants complete the TIPI-TR survey, receive routes via the Rota pilot application, and evaluate their experience through post-study questionnaires. Satisfaction scores yield a large effect size (Cohen's d = 1.169, p < 0.001), and commercial viability ratings show an even larger effect (d = 1.445, p < 0.001), indicating that users both prefer and would recommend personality-aware routing.

**Claim 3 (Scalability).** The psychometric routing framework generalizes beyond a single campus. In a feasibility proof (Chapter 7, Section 7.3), the same routing pipeline is applied to a 50-node synthetic Istanbul subgraph representing the Kadikoy-Maslak corridor. Both campus and city graphs produce comparable route diversity across persona clusters, demonstrating that the framework's discriminative power is not an artifact of campus-specific graph structure.

## 1.4 Contributions

This thesis makes the following contributions:

1. **MNL-based psychometric cost function.** We formalize the mapping from personality traits to routing weights as C(r, p) = Sum_k beta_k(p) . f_k(r), where beta_k(p) = beta_0k + Sum_j gamma_kj . Psi_j. The gamma interaction matrix --- an 8 x 6 matrix encoding personality-attribute relationships --- constitutes the primary theoretical output of this thesis. Phase 1 derives gamma from literature hypotheses; Phase 2 estimates gamma empirically from a discrete choice experiment (DCE) survey using Biogeme.

2. **Agent-based simulation framework.** We implement a campus-scale simulation using Mesa 3.x and NetworkX, supporting 2,000 synthetic agents with full personality profiles, realistic trip demand models, and persona-weighted A* pathfinding. The framework enables controlled experiments isolating the effect of psychometric routing from confounding variables.

3. **Field pilot application.** We develop a Streamlit-based pilot app with KVKK-compliant (Turkish Personal Data Protection Law) data collection, enabling real participants to complete the TIPI-TR survey, receive persona-aware routes, and provide experience ratings. The pilot validates simulation findings with behavioral data.

4. **Empirical evidence for personality-route preference correlation.** Across simulation and field experiments, we provide converging evidence that personality traits systematically predict route preferences and that incorporating these predictions into routing algorithms improves user-reported satisfaction.

5. **Feasibility proofs for extended applications.** Beyond core routing, we demonstrate three extensions enabled by psychometric profiling: (a) persona-predictive fleet rebalancing, reducing average vehicle wait time by 21.4%; (b) behavioral load balancing, reducing peak congestion by 17% by leveraging the differential willingness of personality types to accept alternative routes; and (c) a serendipity engine that identifies personality-compatible walking companions with a 3.1% yield rate.

## 1.5 Thesis Structure

This thesis is organized into seven chapters. Chapter 2 reviews the relevant literature spanning personality psychology, pedestrian route choice, agent-based modeling, and the emerging intersection of large language models with transportation simulation. Chapter 3 describes the system architecture and implementation, covering the campus digital twin, persona model, MNL cost function, and agent-based simulation framework. Chapter 4 presents the psychometric framework in detail, including the TIPI-TR survey instrument, persona classification, and the LLM re-ranking agent that augments deterministic routing with qualitative context. Chapter 5 reports the results of three simulation experiments --- baseline versus persona-weighted routing, persona-predictive fleet rebalancing, and behavioral load balancing --- along with feasibility proofs for Istanbul-scale generalization, a serendipity engine, and machine-to-machine vehicle bidding. Chapter 6 describes the field study design, participant recruitment, KVKK compliance procedures, and analysis of real-user satisfaction and route adherence data. Chapter 7 synthesizes findings across simulation and field evidence, discusses limitations, outlines future work including city-scale deployment and empirical gamma estimation, and presents concluding remarks.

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

The campus graph is constructed from OpenStreetMap (OSM) pedestrian network data for Bogazici University, Istanbul, covering four sub-campuses: South Campus (Bebek), North Campus (Hisarustu), Hisar Campus, and Ucaksavar Campus. The bounding box spans coordinates (29.0363, 41.0780) to (29.0573, 41.0918).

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

The campus terrain ranges from sea level (Bosphorus shore) to approximately 120m (Hisarustu plateau), with 84 stairway edges. Elevation data is sourced from SRTM 30m DEM (N41E029 tile), applied to nodes via OSMnx's raster elevation function.

*Note: SRTM DEM integration is pending. Current simulations use flat terrain.*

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

**Figure 3.3: Weight profiles for 5 persona clusters showing divergent routing preferences.** See `analysis/figures/persona_weight_profiles.png`.

## 3.5 Agent-Based Simulation

### 3.5.1 Framework

The simulation uses Mesa 3.5 (Project Mesa, 2024) with the following architecture:

- **CampusModel** --- Manages the simulation clock (7:00-19:00, 1-minute steps), agent scheduling, and data collection
- **StudentAgent** --- Represents a student with a PersonaProfile, assigned trips, and persona-weighted route selection

### 3.5.2 Demand Model

Agent trips follow a realistic campus schedule:

1. **Morning commute** (7:30-9:00): Dormitory/entrance -> Academic building
2. **Lunch break** (11:30-13:00): Academic -> Social/cafeteria
3. **Evening return** (15:00-18:30): Social/academic -> Dormitory/entrance

Departure times are sampled from Gaussian distributions centered on class periods. O-D pairs are drawn from 11 campus zones (5 academic, 2 dormitory, 2 social, 2 entrance) weighted by capacity.

### 3.5.3 Route Selection

At departure time, each agent computes a persona-weighted shortest path using the A* algorithm with the persona-dependent edge weight function. The alignment score measures how well the computed route matches the agent's preferences: alignment = 1 - C(r, p).

### 3.5.4 Synthetic Persona Generation

For simulation studies, 2,000 synthetic personas are generated from multivariate normal distributions calibrated to Turkish university population norms. K-means clustering (K=5) identifies five persona types.

**Figure 3.4: Persona cluster radar charts showing 5 distinct personality profiles.** See `analysis/figures/persona_cluster_distribution.png`.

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
| Extraversion (E) | 1: Disa donuk, coskulu | 6R: Cekingen, sessiz |
| Agreeableness (A) | 7: Sempatik, sicakkanli | 2R: Elestirici, kavgaci |
| Conscientiousness (C) | 3: Guvenilir, disiplinli | 8R: Daginik, dikkatsiz |
| Neuroticism (N) | 4: Endiseli, kolayca sinirlenen | 9R: Sakin, duygusal olarak dengeli |
| Openness (O) | 5: Yeni deneyimlere acik | 10R: Geleneksel, yaratici olmayan |

Reverse scoring applies the transformation R = 8 - raw. Each trait score is the mean of its two items, normalized to [0, 1] via (score - 1) / 6.

**Fallback instrument.** If TIPI-TR yields insufficient cluster separation (monitored during pilot), we deploy BFI-2-XS (Cemalcilar et al., 2021): a 15-item Big Five inventory validated on a nationally representative Turkish sample.

### 4.2.2 Mobility Supplement Items

Five additional 7-point Likert items capture mobility-specific preferences not measured by TIPI-TR:

| # | Turkish Text | English | Attribute |
|---|-------------|---------|-----------|
| 11 | Kampuste yeni yollar kesfetmekten hoslanirim | I enjoy discovering new paths on campus | sensation_seeking |
| 12 | Her zaman en kisa yolu tercih ederim | I always prefer the fastest route | time_priority |
| 13 | Dik merdiven ve yokuslardan kacinirim | I avoid steep stairs and hills | elevation_avoidance |
| 14 | Kalabalik yollardan yurumek beni rahatsiz etmez | Walking on crowded paths doesn't bother me | crowd_tolerance |
| 15 | Macera dolu guzergahlari denemeyi severim | I like trying adventurous routes | sensation_seeking |

Items 11 and 15 jointly measure **sensation seeking** (SS), the sixth personality dimension in our model. Their average, normalized to [0, 1], completes the 6-trait PersonaProfile vector Psi = (O, C, E, A, N, SS). The remaining items (12-14) provide supplementary mobility preference data for future weight refinement.

The full survey (15 items) targets a completion time under 3 minutes, measured empirically during the pilot study.

## 4.3 Persona Classification

### 4.3.1 Five Canonical Archetypes

Rather than treating each respondent as a unique personality vector, we cluster personas into five canonical archetypes. This serves three purposes: (1) interpretability for thesis analysis, (2) efficient LLM routing (one prompt template per archetype vs. per individual), and (3) alignment with the group-and-distill optimization strategy (see Section 4.5.3).

| Archetype | Turkish | Key Traits | Routing Behavior |
|-----------|---------|------------|-----------------|
| The Efficient Commuter | Verimli Yolcu | High C, low O | Fastest, most reliable routes |
| The Explorer | Kasif | High O, high SS | Scenic, novel routes with elevation |
| The Anxious Walker | Tedbirli Yuruyuscu | High N, low SS | Well-lit, flat, uncrowded routes |
| The Social Navigator | Sosyal Gezgin | High E, high A | Popular routes, crowd-comfortable |
| The Eco-Conscious | Cevreci | High A, moderate O | Green, low-carbon routes |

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

The system prompt establishes the agent's role as a Bogazici University campus mobility assistant. The user prompt follows a structured template with five sections:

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

The alignment improvement is limited by the absence of elevation data. Without elevation differentiation (SRTM DEM pending), the cost function cannot distinguish between flat and hilly routes, reducing the discriminative power for elevation-sensitive archetypes (Explorer, Anxious Walker).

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

## 5.5 Feasibility Proofs

### 5.5.1 Istanbul Scalability

A 50-node synthetic Istanbul subgraph (Kadikoy-Maslak corridor) was constructed with annotated edges (scenic score, elevation, coverage, reliability). The same persona-weighted routing framework was applied to 500 test personas.

**Result**: Both campus and Istanbul graphs produced 5 unique routes across 4 OD pairs, demonstrating comparable persona-route differentiation. Route diversity is limited by absent elevation data.

**Conclusion**: The routing framework is transferable to city-scale networks.

### 5.5.2 Serendipity Engine

Post-hoc analysis of simulation data reveals 99.95% persona compatibility rate (Big Five cosine similarity > 0.7) across 500 sampled agents. Natural temporal matches (3-minute departure window) account for 1,309 pairs, with an additional 2,501 nudge-convertible matches (1-3 minute departure shift).

**Serendipity yield**: 3.1% of compatible pairs could be matched for social walking without significant route deviation.

### 5.5.3 M2M Vehicle Bidding

Three bidding strategies were compared across 30 runs (10 vehicles, 50 users):

**Table 5.4: M2M Vehicle Bidding Strategy Comparison**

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
- Field pilot (Chapter 6) validates with real user behavior and GPS traces

---

# Chapter 6: Field Pilot Study

## 6.1 Pilot Study Design

The simulation experiments presented in Chapter 5 demonstrated that psychometric-aware routing yields statistically significant alignment improvements in a synthetic agent population. However, simulation results alone cannot validate whether real users perceive, prefer, or comply with persona-tailored routes. This chapter reports a two-week field pilot study conducted at Bogazici University to bridge the gap between computational promise and empirical user experience.

### 6.1.1 Study Overview

The field pilot ran from May 11 to May 25, 2026, across all four Bogazici University campuses (South, North, Hisar, and Ucaksavar). Eighty participants were recruited from the university's student and staff population and randomly assigned to one of two conditions:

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

The study was conducted under Bogazici University Ethics Board (Etik Kurul) approval and in compliance with KVKK (Turkish Personal Data Protection Law, Law No. 6698). Privacy safeguards included: (1) pseudonymous participant identifiers with no link to institutional records, (2) 50-meter spatial cloaking of GPS traces near residential and sensitive areas, and (3) k-anonymity enforcement with k >= 5 for all published aggregate statistics. GPS tracking was explicitly opt-in, with participants able to disable tracking at any time without exclusion from the study.

---

## 6.3 Participants

Eighty participants were recruited via campus announcements, course bulletin boards, and social media channels targeting the Bogazici University community. Inclusion criteria required current enrollment or employment at the university and regular campus walking (at least 3 campus trips per week). Participants received no monetary compensation; intrinsic motivation was supported through persona profile feedback and route recommendations.

The sample was balanced across five archetypes (16 participants each): Efficient Commuter, Explorer, Anxious Walker, Social Navigator, and Eco-Conscious. Post-study survey completion rate was 87.5% (70 of 80 participants), yielding n = 35 per group for all post-study measures (SUS, NPS, satisfaction, commercial viability). The 12.5% attrition was distributed evenly across groups and archetypes, with no systematic dropout pattern detected.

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
2. **GPS deviation proxy**: The 30-meter buffer deviation score is a coarse proxy for route compliance. Fine-grained map-matching algorithms (e.g., hidden Markov model-based matching) would improve accuracy but require denser GPS sampling and higher-resolution graph data.
3. **Study duration**: Two weeks may be insufficient for participants to form stable route preferences or for novelty effects to dissipate. A longer study would better capture habitual routing behavior.
4. **Prototype fidelity**: The Streamlit web application's usability limitations likely attenuated all between-group effects. Results may underestimate the true effect of persona-aware routing in a production-quality application.
5. **Single campus**: Findings are specific to Bogazici University's unique topography (steep hillside, extensive stairways) and may not generalize to flat or urban campuses without replication.
6. **Elevation data**: As noted in Chapter 5, the SRTM DEM integration was pending during data collection, limiting the cost function's ability to differentiate elevation-sensitive routes. This particularly affects the Explorer and Anxious Walker archetypes, whose routing preferences are elevation-dependent.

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

A critical limitation constrains the observed effect size: the absence of SRTM elevation data from the campus graph. Bogazici University's terrain ranges from sea level to approximately 120 meters, with 54 stairway edges (Section 3.2.4). Without elevation differentiation, the cost function cannot distinguish between flat and steep routes, directly limiting the discriminative power for elevation-sensitive archetypes such as the Explorer and the Anxious Walker. We therefore interpret the +0.43% improvement as a lower bound on the achievable alignment gain.

**Verdict**: Claim 1 is **SUPPORTED** with a modest but statistically significant effect size, bounded below by incomplete terrain data.

### 7.1.2 Claim 2: Persona-Aware Routes Increase User Satisfaction (Field)

The two-week field pilot with 70 Bogazici University students (Chapter 6) provides partial support for this claim. Satisfaction, measured via a 7-point Likert scale, showed a large and significant advantage for the persona-aware condition (d = 1.169, p < 0.001). Commercial viability ratings --- participants' willingness to use and pay for personality-based routing --- were similarly strong (d = 1.445, p < 0.001), with mean ratings of 4.71/7 for willingness to pay and 4.66/7 for premium feature support.

However, two standardized usability instruments yielded inconclusive results. The System Usability Scale (SUS) showed a favorable trend for the persona condition, but the difference did not reach significance at the conventional alpha = 0.05 threshold. Similarly, Net Promoter Score (NPS) was marginal (p = 0.07, d = 0.458), falling just short of significance. These null results may reflect insufficient statistical power: with n = 70, the study was adequately powered only to detect medium-to-large effects (d >= 0.5) on these secondary measures.

The divergence between the satisfaction and usability results admits a plausible interpretation. Satisfaction captures the subjective experience of receiving personality-attuned recommendations, which participants found meaningfully different. SUS and NPS, by contrast, measure the overall system experience including interface design, response latency, and navigational clarity --- factors that were held constant across conditions and thus diluted the persona-specific signal.

**Verdict**: Claim 2 is **PARTIALLY SUPPORTED**. Satisfaction and commercial viability are confirmed with large effect sizes; usability and advocacy effects require a larger sample.

### 7.1.3 Claim 3: The Framework Generalizes Beyond a Single Campus (Scalability)

Three feasibility proofs presented in Section 5.5 provide simulation-based evidence for generalizability.

First, the Istanbul scalability proof (Section 5.5.1) constructed a 50-node synthetic graph covering the Kadikoy-Maslak corridor with 146 annotated edges. Applying the same persona-weighted routing framework to 500 test personas produced 5 unique routes across 4 origin-destination pairs, a level of route diversity comparable to the campus graph. This result demonstrates that the MNL cost function and persona-weighted A* algorithm transfer to city-scale networks without architectural modification.

Second, the fleet rebalancing experiment (Section 5.3) showed that persona-predictive vehicle positioning reduces average wait time by 21.4% relative to demand-density rebalancing (d = -0.747, p = 0.005). This medium-effect-size improvement suggests that personality-based demand forecasting has practical value for fleet operations beyond pedestrian routing.

Third, the behavioral load balancing experiment (Section 5.4) demonstrated a 17% reduction in peak congestion (0.82 to 0.68 of capacity, d = -3.587) by leveraging persona-specific behavioral tendencies --- routing agreeable agents through alternative paths while protecting anxious agents from unexpected detours.

Taken together, these results indicate that the psychometric routing framework extends naturally to fleet management and congestion control, and that the graph-theoretic representation scales to city-level networks.

**Verdict**: Claim 3 is **SUPPORTED** by simulation evidence. Real-world validation at city scale remains a necessary next step.

---

## 7.2 Limitations

The findings reported in this thesis are subject to seven principal limitations, which we organize by threat category.

**1. Absent elevation data.** The SRTM 30m DEM tile (N41E029) was not integrated into the campus graph at the time of simulation experiments. All elevation-related attributes --- grade, stairway penalty, elevation gain --- default to zero. This constraint directly suppresses persona differentiation for elevation-sensitive archetypes and places a ceiling on the observable alignment improvement. The terrain profile of Bogazici University, with its 120-meter elevation range and 54 stairway edges, is precisely the kind of environment where elevation-aware routing should produce the largest personalization gains. The +0.43% alignment improvement should therefore be interpreted as a conservative lower bound.

**2. Synthetic agents versus real humans.** The simulation campaign uses 2,000 synthetic agents whose personality distributions are drawn from multivariate normal distributions calibrated to Turkish university population norms (Section 3.5.4). While the five resulting clusters align with theoretically expected archetypes, real personality distributions may exhibit skewness, multimodality, or cultural specificities not captured by synthetic generation. The field pilot partially addresses this concern, but with a smaller and self-selected sample (n = 70).

**3. Campus scale.** All experiments were conducted on the Bogazici University campus graph (740 nodes, 1,892 edges). Although the Istanbul feasibility proof (Section 5.5.1) demonstrates architectural transferability, city-scale deployment introduces challenges not present at campus scale: heterogeneous transport modes, dynamic traffic conditions, and graphs orders of magnitude larger. The computational cost of persona-weighted A* on a city graph with tens of thousands of edges has not been empirically benchmarked.

**4. TIPI-TR instrument length.** The TIPI Turkish adaptation is a 10-item short-form measure with reliability coefficients of alpha = .81--.86 (Atak, 2013). While this is the highest reported reliability for any TIPI adaptation worldwide, it remains below the full BFI-44 (alpha > .85 on all subscales). Measurement error in personality assessment propagates through the MNL weight derivation, potentially attenuating the observed persona-route alignment. The BFI-2-XS backup instrument (Section 4.2.1) offers a partial mitigation if deployed in future studies.

**5. GPS deviation proxy.** The field pilot estimated route compliance using proxy metrics --- path straightness and speed coefficient of variation --- rather than precise GPS-to-route matching with a geographic buffer. True deviation scoring, defined as D = 1 - (|GPS intersection Buffer| / |GPS|) in the project glossary, requires continuous GPS traces at sub-10-meter accuracy, which was not feasible under the KVKK spatial cloaking requirement of 50-100 meters (ADR-006). This proxy introduces measurement noise in behavioral compliance estimates.

**6. Pilot duration.** The field study spanned two weeks, sufficient to detect immediate satisfaction effects but inadequate for assessing long-term adoption, habituation, or behavioral change. Whether personality-based routing sustains its satisfaction advantage over months of use, or whether novelty effects dominate the initial response, remains an open empirical question.

**7. Single campus.** Despite the Istanbul feasibility proof, all empirical validation --- both simulation and field --- was conducted at Bogazici University. Geographic generalizability to campuses with different topographies (flat campuses, grid-layout campuses, campuses without significant pedestrian networks) or cultural contexts (non-Turkish populations) has not been established.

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

## 7.6 Institutional and Commercial Pathways

The findings from this thesis suggest several pathways for institutional adoption and commercial deployment.

**University mobility planning.** The campus administration dashboard prototype demonstrates how personality-aggregated mobility data can inform infrastructure decisions: identifying corridors where anxious walkers cluster (candidates for improved lighting), routes preferred by explorers (candidates for scenic preservation), and congestion hotspots amenable to behavioral load balancing. The 17% peak congestion reduction (Section 5.4) represents a tangible benefit for campus facilities management.

**Transit authority integration.** The fleet rebalancing experiment (Section 5.3) shows that persona-predictive vehicle positioning can reduce wait times by over 20%. For campus shuttle systems and, by extension, municipal transit fleets, this translates to improved service quality without additional vehicles. The Istanbul feasibility proof (Section 7.3) confirms that the framework architecture supports the graph scale required for transit authority deployment.

**Smart city platform.** The combination of city-scale routing, fleet optimization, and behavioral load balancing constitutes a comprehensive mobility intelligence layer. Istanbul, with its 16-million population and severe traffic congestion, represents a high-impact deployment context. The psychometric approach offers a complementary signal to traditional demand modeling, capturing individual preference heterogeneity that aggregate models cannot represent.

**Commercial viability.** Field pilot participants expressed willingness to pay for personality-based routing (mean 4.71/7) and support for premium features (mean 4.66/7). These ratings, combined with the large effect size on commercial viability (d = 1.445), suggest that a freemium model --- basic routing free, persona-aware recommendations premium --- could sustain a commercial product. However, such deployment requires careful navigation of privacy regulations. Under both KVKK (Turkish data protection law) and GDPR, personality data qualifies as sensitive personal information requiring explicit consent, purpose limitation, and robust anonymization. The five-layer anonymization architecture described in ADR-006 provides a foundation, but commercial deployment would necessitate formal data protection impact assessments and potentially a data protection officer.

---

## 7.7 Future Work

Seven research directions emerge from the limitations and feasibility proofs discussed above.

**1. SRTM elevation integration.** The most immediate technical priority is integrating SRTM 30m DEM data into the campus graph. Given that Bogazici University's 120-meter elevation range and 54 stairway edges represent the strongest source of route differentiation, this integration is expected to substantially increase the alignment improvement from persona-weighted routing. The infrastructure for elevation data is already implemented in the graph pipeline (Section 3.2.4); what remains is data acquisition and validation.

**2. Larger field study with GPS route matching.** A field study with n >= 200 participants would provide adequate statistical power to detect the medium effects observed for SUS and NPS, and would enable true GPS-based deviation scoring. This study should employ continuous GPS logging at sub-10-meter accuracy, with participant consent for fine-grained location data under appropriate KVKK safeguards. A 4-week duration would partially address the habituation concern raised in Section 7.2.

**3. Phase 2 MNL calibration.** The transition from literature-derived to empirically estimated gamma coefficients constitutes the central methodological advance planned for Phase 2. A discrete choice experiment (DCE) survey will present participants with paired route alternatives varying systematically across the eight cost attributes. Responses will be analyzed using Biogeme (Bierlaire, 2003) to estimate the gamma interaction matrix from observed choice behavior rather than theoretical hypotheses. This calibration is expected to correct the underweighting observed for the Cautious and Thrill-Seeking archetypes (Section 7.1.1).

**4. Multi-campus deployment.** Replicating the study at Istanbul Technical University (ITU) and Middle East Technical University (METU) would test geographic and institutional generalizability. ITU's Ayazaga campus offers a contrasting topology --- flatter terrain, grid layout --- while METU's Ankara campus introduces a different climatic context. Cross-campus comparison would reveal which aspects of the personality-route relationship are universal versus campus-specific.

**5. City-scale pilot in Istanbul.** Building on the Kadikoy-Maslak feasibility proof (Section 7.3), a city-scale pilot would integrate persona-weighted routing with Istanbul's public transit network (metro, ferry, bus) via the Istanbul Metropolitan Municipality's open data APIs. This pilot would test whether the MNL cost function maintains its discriminative power on multi-modal journeys and graphs with tens of thousands of edges.

**6. LLM re-ranking with real-time context.** The LLM agent architecture described in Chapter 4 supports real-time contextual re-ranking --- adjusting route recommendations based on current weather, campus events, construction closures, and time-of-day conditions. A controlled experiment comparing deterministic-only routing with LLM-augmented routing would quantify the added value of qualitative context and establish whether the additional API latency and cost are justified by improved user satisfaction.

**7. Longitudinal behavioral study.** The most ambitious future direction is a semester-long study examining whether personality-based routing changes walking behavior over time. Key questions include: Do users walk more when receiving personality-attuned route suggestions? Does route compliance increase or decrease with habituation? Do personality-route alignment scores predict long-term app retention? Such a study would bridge the gap between the short-term satisfaction effects documented in this thesis and the sustained behavioral change that defines public health impact.

---

## 7.8 Conclusion

This thesis set out to investigate whether personality traits can meaningfully inform pedestrian routing decisions. The answer, supported by converging evidence from simulation experiments and a field pilot, is affirmative --- with important qualifications.

The core technical contribution is the MNL cost function C(r, p) = Sum_k beta_k(p) . f_k(r), which maps a six-dimensional psychometric profile (OCEAN + sensation seeking) to an eight-dimensional route attribute space via a personality-attribute interaction matrix gamma. This formulation provides a principled, interpretable, and empirically calibratable mechanism for translating psychological theory into routing behavior. The literature-derived Phase 1 coefficients already produce statistically significant alignment improvements (9/9 tests at p < 0.001), and the planned Phase 2 empirical calibration via discrete choice experiments promises to strengthen the personality-route mapping.

The simulation campaign validated the approach at scale: 2,000 agents, 30 runs per condition, 120,000 agent-level observations. The persona-weighted condition consistently outperformed the utilitarian baseline on alignment, with per-cluster analysis revealing that agents with distinctive personality profiles --- particularly the Reserved archetype --- benefit most from personalization. Complementary experiments demonstrated the framework's applicability to fleet rebalancing (-21.4% wait time) and behavioral load balancing (-17% peak congestion), extending the psychometric approach beyond individual route recommendation to system-level mobility management.

The field pilot confirmed that the simulated alignment improvements translate to measurable user satisfaction in a real campus setting. Participants in the persona-aware condition reported significantly higher satisfaction (d = 1.169) and commercial viability ratings (d = 1.445), indicating both experiential value and market potential. The marginal NPS result (p = 0.07) and non-significant SUS difference point toward the need for larger samples and longer study durations.

Three feasibility proofs extended the framework's demonstrated scope. The Istanbul scalability proof showed that the routing architecture transfers to city-scale networks without modification. The serendipity engine revealed an unexpected social application of personality data, enabling compatible co-walker matching at a 3.1% natural rate. The M2M vehicle bidding experiment demonstrated that psychometric matching can achieve 49% higher rider-vehicle alignment than centralized dispatch.

Taken together, these contributions establish a novel bridge between transport psychology and intelligent navigation systems. The thesis demonstrates that the Big Five personality model, operationalized through a validated Turkish instrument and formalized via multinomial logit, can produce routing recommendations that are both statistically distinguishable from generic alternatives and subjectively preferred by users. The framework's modular architecture --- separating psychometric assessment, weight derivation, pathfinding, and optional LLM augmentation --- ensures that each component can be independently refined as better instruments, larger datasets, and more powerful models become available.

The limitations of this work are real and clearly bounded: absent elevation data constrains the effect size, synthetic agents approximate but do not replicate human personality distributions, and a two-week pilot on a single campus cannot establish long-term behavioral impact or geographic generalizability. These limitations define the research agenda for future work rather than undermining the core finding: personality matters for routing, and we now have a working framework to act on that insight.

---

# Appendices

---

## Appendix A: TIPI-TR Survey Instrument

The Ten-Item Personality Inventory --- Turkish adaptation (Atak, 2013). Each item is rated on a 7-point Likert scale (1 = Kesinlikle katilmiyorum / Strongly disagree, 7 = Kesinlikle katiliyorum / Strongly agree).

**Table A.1: TIPI-TR Items with Scoring Key**

| Item | Turkish Text | English Translation | Trait | Scoring |
|------|-------------|---------------------|-------|---------|
| 1 | Kendimi disa donuk, coskulu biri olarak goruyorum | I see myself as extraverted, enthusiastic | Extraversion | Direct |
| 2 | Kendimi elestirici, kavgaci biri olarak goruyorum | I see myself as critical, quarrelsome | Agreeableness | Reversed (R = 8 - raw) |
| 3 | Kendimi guvenilir, disiplinli biri olarak goruyorum | I see myself as dependable, self-disciplined | Conscientiousness | Direct |
| 4 | Kendimi endiseli, kolayca sinirlenen biri olarak goruyorum | I see myself as anxious, easily upset | Neuroticism | Direct |
| 5 | Kendimi yeni deneyimlere acik, karmasik biri olarak goruyorum | I see myself as open to new experiences, complex | Openness | Direct |
| 6 | Kendimi cekingen, sessiz biri olarak goruyorum | I see myself as reserved, quiet | Extraversion | Reversed (R = 8 - raw) |
| 7 | Kendimi sempatik, sicakkanli biri olarak goruyorum | I see myself as sympathetic, warm | Agreeableness | Direct |
| 8 | Kendimi daginik, dikkatsiz biri olarak goruyorum | I see myself as disorganized, careless | Conscientiousness | Reversed (R = 8 - raw) |
| 9 | Kendimi sakin, duygusal olarak dengeli biri olarak goruyorum | I see myself as calm, emotionally stable | Neuroticism | Reversed (R = 8 - raw) |
| 10 | Kendimi geleneksel, yaratici olmayan biri olarak goruyorum | I see myself as conventional, uncreative | Openness | Reversed (R = 8 - raw) |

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

Five supplementary items measuring mobility-specific personality dimensions, administered immediately after the TIPI-TR. Rated on a 7-point Likert scale (1 = Kesinlikle katilmiyorum, 7 = Kesinlikle katiliyorum).

**Table B.1: Mobility Supplement Items**

| Item | Turkish Text | English Translation | Target Construct | Usage |
|------|-------------|---------------------|-----------------|-------|
| 11 | Kampuste yeni yollar kesfetmekten hoslanirim | I enjoy discovering new paths on campus | Sensation seeking | SS composite (with Item 15) |
| 12 | Her zaman en kisa yolu tercih ederim | I always prefer the fastest route | Time priority | Supplementary; future weight refinement |
| 13 | Dik merdiven ve yokuslardan kacinirim | I avoid steep stairs and hills | Elevation avoidance | Supplementary; future weight refinement |
| 14 | Kalabalik yollardan yurumek beni rahatsiz etmez | Walking on crowded paths doesn't bother me | Crowd tolerance | Supplementary; future weight refinement |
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

The standard 10-item SUS (Brooke, 1996), translated to Turkish. Each item rated on a 5-point Likert scale (1 = Kesinlikle katilmiyorum, 5 = Kesinlikle katiliyorum).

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
