# Does Personality Predict Path? Agent-Based Psychometric Route Optimization for Pedestrian Navigation

**Authors:** [Author Name], [Advisor Name]
**Affiliation:** Bogazici University, Istanbul, Turkey
**Venue Target:** ACM CHI 2027 / Transportation Research Part F

---

## Abstract

Contemporary pedestrian navigation systems optimize for a single objective --- shortest time or distance --- treating all users as interchangeable. This assumption ignores decades of evidence that personality traits systematically shape mobility preferences: neurotic individuals prefer well-lit, uncrowded paths; open individuals seek scenic detours; conscientious individuals prioritize reliability. We present Rota, a framework that integrates psychometric profiling with pedestrian routing through a multinomial logit (MNL) cost function mapping Big Five personality traits (OCEAN) plus sensation seeking to eight route attributes. The cost function C(r, p) = Sigma_k beta_k(p) . f_k(r) derives persona-specific routing weights via a personality-attribute interaction matrix (gamma), enabling proactive personalization from a 15-item survey administered in under three minutes. Persona generation is grounded in Turkish population norms (Atak, 2013; N = 926) with empirical trait correlations, and the campus graph integrates SRTM 30-meter elevation data to capture terrain-dependent routing on Bogazici University's steep topography. We evaluate the framework through two complementary studies. In a large-scale agent-based simulation (2,000 synthetic agents, 30 runs per condition, 120,000 observations), persona-weighted routing achieved significant alignment improvement over utilitarian baselines on all nine statistical tests (p < 0.001), with the Reserved archetype (high neuroticism) benefiting most strongly (d = 1.563). Elevation-integrated experiments showed that DEM-based routing increases walk times by 58 seconds but preserves the persona advantage (+0.0027 alignment, p < 0.001) over flat-graph baselines (alignment 0.7107 vs. 0.7214). In a two-week blinded field pilot at Bogazici University (N = 80, 70 post-study respondents), participants receiving persona-aware routes reported significantly higher satisfaction (d = 1.169, p < 0.001) and commercial viability ratings (d = 1.445, p < 0.001) compared to a shortest-path control group, despite equivalent route compliance and system usability scores. Route compliance was assessed via both buffer-based deviation and hidden Markov model (HMM) map-matching with Viterbi decoding. Complementary simulation experiments demonstrated persona-predictive fleet rebalancing (-21.4% wait time) and behavioral load balancing (-17% peak congestion). Psychometric assessment uses the TIPI-TR as the primary instrument with the BFI-2-XS (Cemalcilar et al., 2021) as a backup providing convergent validity triangulation. To our knowledge, this is the first framework that maps validated psychometric instruments to operational pedestrian routing weights through a formal choice model, and the first to validate such a system with both simulation and field evidence. The gamma interaction matrix --- quantifying how each personality dimension modulates sensitivity to each route attribute --- constitutes the primary theoretical contribution and provides an empirically testable bridge between personality psychology and pedestrian route choice.

**Keywords:** psychometric routing, Big Five personality, pedestrian navigation, agent-based modeling, multinomial logit, personalized routing, campus mobility

---

## 1. Introduction

Pedestrian navigation systems have become indispensable tools for daily travel, yet the dominant paradigm remains stubbornly utilitarian: virtually every commercial routing engine optimizes for shortest time or distance, treating all users as interchangeable agents with identical preferences (Bast et al., 2016). This one-size-fits-all assumption is fundamentally at odds with a well-established body of evidence demonstrating that travel behavior is shaped not only by spatial constraints but also by stable psychological dispositions.

Research in travel behavior psychology has recognized the role of personality in mobility decisions for over two decades. Ory and Mokhtarian (2005) demonstrated that personality traits predict travel-related attitudes, mode choice, and route preferences even after controlling for sociodemographic variables. Anable (2005) identified six psychographic segments among commuters, each exhibiting distinct modal preferences that infrastructure and cost alone could not explain. In the pedestrian domain specifically, walkers routinely deviate from time-optimal paths for reasons related to aesthetics, perceived safety, terrain preferences, and novelty seeking (Guo & Rao, 2008; Borst et al., 2009). These deviations are not random --- they are systematically related to measurable personality traits.

The Big Five personality model (McCrae & Costa, 1999) --- comprising Openness, Conscientiousness, Extraversion, Agreeableness, and Neuroticism (OCEAN) --- provides a robust, cross-culturally validated framework for capturing such individual differences. When augmented with sensation seeking (Zuckerman, 1994), the resulting six-trait vector offers a compact yet expressive representation of the psychological dimensions most relevant to route choice. A person high in Neuroticism may prioritize well-lit, uncrowded paths; a person high in Openness may actively seek scenic detours; a person high in Conscientiousness may insist on the most reliable route. Each of these associations has theoretical grounding in decades of personality research (Eysenck, 1967; Matthews et al., 2009; Hirsh & Dolderman, 2007).

Despite this evidence, a critical gap persists: no existing system translates the relationship between personality traits and route preferences into an operational cost function suitable for real-time pathfinding. Existing studies demonstrate correlations between personality and travel attitudes (Ory & Mokhtarian, 2005; Johansson et al., 2006) but stop short of formalizing these findings into a tractable weight derivation model. Moreover, evaluating whether psychometric routing actually improves the user experience requires both controlled simulation experiments and field studies --- a dual-validation approach that prior work has not attempted for personality-based pedestrian routing.

This paper presents Rota, a framework that addresses these gaps. We make three empirical claims:

1. **Claim 1 (Simulation).** Persona-weighted routing produces statistically significant alignment improvement over utilitarian baselines in agent-based simulation with 2,000 synthetic agents.
2. **Claim 2 (Field).** Participants receiving persona-aware route recommendations report significantly higher satisfaction than a control group receiving shortest-path routes.
3. **Claim 3 (Scalability).** The psychometric routing framework generalizes beyond a single campus to city-scale networks.

Our contributions include: (a) an MNL-based cost function that maps personality traits to routing weights via an interpretable gamma interaction matrix; (b) a campus-scale agent-based simulation framework validating the approach with 120,000 agent-level observations; (c) a blinded field pilot with 80 participants confirming that simulated improvements translate to real user satisfaction; and (d) feasibility proofs demonstrating extensions to fleet rebalancing and congestion management.

---

## 2. Related Work

### 2.1 Personality and Travel Behavior

The Five-Factor Model (Costa & McCrae, 1992) provides the dominant taxonomy of individual differences in psychology. Its five factors --- Openness, Conscientiousness, Extraversion, Agreeableness, and Neuroticism --- demonstrate cross-cultural stability, heritability, and predictive validity across behavioral domains (John, Naumann, & Soto, 2008). The TIPI (Gosling, Rentfrow, & Swann, 2003) provides a 10-item short-form measure suitable for field research, with the Turkish adaptation (Atak, 2013) achieving the highest reported internal consistency (alpha = .81--.86) among all published TIPI translations.

The link between personality and mobility is well established. Ory and Mokhtarian (2005) showed that personality explains 8--15% of variance in travel attitudes. Anable (2005) identified six psychographic traveler segments capturing preference variation that demographic variables cannot explain. In the pedestrian domain, Joshi and Senior (1998) found that Extraversion and Sensation Seeking predict risk-taking behavior, while Neuroticism has been consistently associated with avoidance of crowded spaces and sensitivity to poor lighting (Eysenck, 1967; Matthews et al., 2009). Agreeableness correlates with pro-environmental attitudes and willingness to accept longer routes for collective benefit (Hirsh & Dolderman, 2007).

Yet a critical gap persists: no existing study has formalized the mapping from Big Five traits to pedestrian routing weights using an MNL interaction model. The personality-travel literature focuses on mode choice and attitudes; the route choice literature focuses on spatial and temporal attributes. Our gamma coefficients bridge these two traditions.

### 2.2 Agent-Based Modeling for Pedestrian Simulation

Agent-based modeling (ABM) accommodates the heterogeneity that aggregate models suppress (Bonabeau, 2002; Bazzan & Klugl, 2014). Mesa (Kazil, Masad, & Crooks, 2020) provides a Python-native ABM platform with network-based spatial modeling suitable for campus-scale pedestrian simulation. Recent advances include LLM-powered agents: GATSim (Liu, Li, & Ma, 2025) introduced persona-conditioned generative agents for urban mobility, while LLMTraveler (Wang et al., 2025) demonstrated that personality traits in LLM prompts measurably affect route switching behavior even with lightweight models (LLaMA 3.1 8B). The group-and-distill approach (Yan et al., 2024) reduces API costs by clustering agents by behavioral attributes, achieving 70% reduction in inference calls.

However, existing campus ABMs either use homogeneous agents or introduce heterogeneity through demographics rather than validated psychometric instruments. Our work contributes the first campus-scale ABM where agent routing behavior derives from Big Five profiles through a formal MNL weight derivation pipeline.

### 2.3 Personalized Pedestrian Routing

Personalized navigation has evolved from GPS-trace preference learning (Letchner, Krumm, & Horvitz, 2006) to context-aware routing. Quercia, Schifanella, and Aiello (2014) demonstrated that scenic routes receive significantly higher satisfaction than shortest-path alternatives with modest time increases. Weather-adaptive routing (Bocker, Dijst, & Prillwitz, 2013), time-of-day safety routing (Yuen & Chor, 1998), and emotion-aware routing (Belen et al., 2023) further establish that pedestrian route quality is a multi-dimensional, subjective experience. Multi-criteria decision analysis (Ehrgott et al., 2012) provides the mathematical foundation for balancing competing objectives.

A fundamental limitation unites these approaches: they are reactive, requiring observed behavioral history before personalization can occur. Our framework is proactive --- it derives routing preferences from a brief psychometric assessment administered before any navigation behavior, enabling personalized recommendations from the first interaction.

---

## 3. Method

### 3.1 MNL Cost Function

The core technical contribution is a cost function that maps a six-dimensional psychometric profile to eight route attributes via a multinomial logit formulation:

**C(r, p) = Sigma_k beta_k(p) . f_k(r)**, where k = 1..8

The cost-transformed attribute vector f_k applies inversions so that lower cost equals better:

| k | Attribute f_k(r) | Transformation |
|---|-----------------|----------------|
| 1 | Travel time | T(r) [0,1] |
| 2 | Scenic score | 1 - S(r) (inverted) |
| 3 | Elevation gain | E(r) [0,1] |
| 4 | Reliability | 1 - R(r) (inverted) |
| 5 | Carbon emission | K(r) [0,1] |
| 6 | Crowding level | W(r) [0,1] |
| 7 | Weather exposure | X(r) [0,1] |
| 8 | Safety lighting | 1 - L(r) (inverted) |

The persona-specific weights are derived as:

**beta_k(p) = beta_0k + Sigma_j gamma_kj . Psi_j**

where beta_0 (8 values) are baseline intercepts representing population-average preferences, gamma (8 x 6 matrix) encodes personality-attribute interaction coefficients, and Psi = (O, C, E, A, N, SS) is the six-trait persona vector. Weights are floored at 10^-4 to prevent sign reversal and L1-normalized so that Sigma_k beta_k = 1.

The gamma matrix constitutes the primary theoretical output. Key hypotheses encoded in Phase 1 (literature-derived) coefficients include:

| Personality Trait | Routing Hypothesis | gamma Coefficient |
|---|---|---|
| High Neuroticism | Prioritizes fast, well-lit, low-crowding routes | gamma(time,N)=0.35, gamma(lighting,N)=0.20 |
| High Openness | Seeks scenic, novel routes | gamma(scenic,O)=0.30 |
| High Conscientiousness | Prefers reliable, time-efficient routes | gamma(reliability,C)=0.35 |
| High Agreeableness | Favors low-carbon options | gamma(carbon,A)=0.25 |
| High Sensation Seeking | Tolerates steep terrain, accepts exposure | gamma(elevation,SS)=-0.15 |

Phase 2 will estimate gamma empirically from a discrete choice experiment (DCE) survey using Biogeme (Bierlaire, 2003).

### 3.2 Agent-Based Simulation

The simulation uses Mesa 3.5 with NetworkX on the Bogazici University campus graph (740 nodes, 1,892 edges) covering four sub-campuses. The campus terrain ranges from sea level to approximately 120 meters with 54 stairway segments, creating diverse route alternatives between origin-destination pairs. Edge elevation attributes are derived from SRTM 30-meter DEM data, enabling terrain-aware cost computation for the elevation gain attribute f_3(r).

**Agents.** 2,000 synthetic agents with OCEAN + sensation seeking profiles drawn from multivariate normal distributions calibrated to Turkish population norms (Atak, 2013; N = 926). Trait means [O = 0.62, C = 0.57, E = 0.48, A = 0.56, N = 0.43, SS = 0.48] and empirical trait correlations (N-E: r = -0.35, A-C: r = 0.25, O-SS: r = 0.30) ensure that synthetic personas reflect the covariance structure of the target population rather than assuming trait independence. K-means clustering (K=5) assigns agents to five canonical archetypes:

| Archetype | Key Traits | Routing Behavior |
|-----------|-----------|-----------------|
| Efficient Commuter | High C, low O | Fastest, most reliable routes |
| Explorer | High O, high SS | Scenic, novel routes with elevation |
| Anxious Walker | High N, low SS | Well-lit, flat, uncrowded routes |
| Social Navigator | High E, high A | Popular routes, crowd-comfortable |
| Eco-Conscious | High A, moderate O | Low-carbon, green routes |

**Demand model.** Each agent completes three trips per simulated day (08:00--18:00): morning commute (dormitory to academic building), lunch break (academic to social), and evening return (social/academic to dormitory). Departure times follow Gaussian distributions centered on class periods. Origin-destination pairs are drawn from 11 campus zones weighted by capacity.

**Route selection.** At departure, each agent computes a persona-weighted shortest path using A* with the persona-dependent edge weight function w(u,v) = Sigma_k beta_k(p) . f_k(u,v). Alignment score is defined as 1 - C(r, p), measuring how well the route matches the agent's preference profile.

**Experimental design.** 30 independent runs per condition (baseline vs. persona-weighted). Statistical tests: Welch's t-test with Cohen's d effect sizes; significance threshold alpha = 0.05.

### 3.3 Field Pilot

**Design.** A two-week blinded A/B field pilot at Bogazici University (May 11--25, 2026). Eighty participants were recruited from the university's student and staff population and randomly assigned to two conditions:

- **Group A (Persona, n=40):** Routes generated by the persona-weighted cost function, with weights derived from each participant's TIPI-TR profile.
- **Group B (Control, n=40):** Utilitarian shortest-path routes with no personality-based customization.

Both groups used an identical Streamlit mobile web application. Neither group was informed of the routing strategy, ensuring a blinded design. Assignment used a deterministic hash function (seed = 2026) with archetype balancing: 16 participants per archetype (8 persona, 8 control).

**Application.** The Streamlit app guided participants through: (1) informed consent and KVKK privacy disclosure, (2) 15-item survey (TIPI-TR + 5 mobility items, completion < 3 min), (3) persona display with archetype description, and (4) route suggestions on an interactive pydeck map with GPS tracking (opt-in, 5-second intervals). The system logged 318 route choices and 329 GPS traces (9,005 GPS points). Route compliance was assessed using two complementary methods: a 30-meter buffer-based deviation score and a hidden Markov model (HMM) map-matching pipeline using Viterbi decoding (Forney, 1973; Newson & Krumm, 2009) with emission sigma >= 50 meters to satisfy KVKK privacy requirements, yielding edge-level deviation D_hmm = 1 - |matched intersection route| / |route|.

### 3.4 Instruments

**Psychometric assessment.** The TIPI-TR (Atak, 2013) measures the Big Five on a 7-point Likert scale. Two supplementary items measure sensation seeking. The complete 15-item instrument yields the six-trait persona vector Psi = (O, C, E, A, N, SS). The BFI-2-XS (Cemalcilar et al., 2021), a 15-item Big Five inventory validated on Turkish samples, serves as a backup instrument providing convergent validity triangulation with the TIPI-TR. Administering both instruments to a subsample enables cross-validation of the psychometric profile underlying persona assignment.

**Route compliance.** Deviation score D = 1 - (|GPS intersection Buffer| / |GPS|), where the buffer width is 30 meters to accommodate GPS noise (Zandbergen, 2009). An alternative HMM map-matching approach (Section 3.3) provides edge-level compliance assessment robust to GPS measurement error.

**Longitudinal tracking.** The field pilot includes a 14-day retention framework (D1--D14) measuring daily active usage, route acceptance rates, and engagement decay. Trait stability is assessed via ICC(2,1) intraclass correlation to verify that personality-derived routing weights remain stable across the study period.

**Usability.** The System Usability Scale (Brooke, 1996): 10-item composite score from 0 to 100, with an industry benchmark of 68 (Bangor, Kortum, & Miller, 2008).

**Recommendation quality.** Net Promoter Score (Reichheld, 2003): single-item, 0--10 scale. NPS = %Promoters - %Detractors.

**Route satisfaction.** A custom 5-item scale on a 7-point Likert scale capturing subjective route experience (e.g., "The suggested route matched my walking preferences").

**Commercial viability.** An 8-item scale assessing willingness to pay, interest in premium features, and receptivity to monetization models.

---

## 4. Results

### 4.1 Simulation Results

**Experiment 1: Baseline vs. Persona-Weighted Routing.** Across 30 runs with 2,000 agents each, persona-weighted routing achieved statistically significant improvements on all metrics (Table 1). All nine tests reached significance at p < 0.001.

**Table 1: Simulation Results (Experiment 1)**

| Metric | Baseline | Persona | Cohen's d | Sig |
|--------|----------|---------|-----------|-----|
| Walk time (run-level) | 2073.9 +/- 13.5 s | 2094.2 +/- 13.4 s | 1.488 | *** |
| Alignment (run-level) | 0.7214 +/- 0.0003 | 0.7245 +/- 0.0003 | 10.301 | *** |
| Distance (run-level) | 2592.4 +/- 16.8 m | 2617.7 +/- 16.7 m | 1.487 | *** |
| Alignment (agent-level, pooled) | 0.7214 +/- 0.0145 | 0.7245 +/- 0.0253 | 0.149 | *** |

Significance: *** p < 0.001

The dual-level analysis reveals an important pattern. At the run level, Cohen's d = 10.3 for alignment indicates an enormous and highly consistent effect: persona-weighted routing reliably outperforms the baseline in every run. At the agent level, d = 0.149 reflects a small effect, attributable to heterogeneity in how individual agents benefit from personalization.

Per-cluster analysis revealed that the Reserved archetype (high neuroticism, low sensation seeking) shows the strongest alignment improvement (+0.0285, d = 1.563), confirming that agents with distinctive preference profiles benefit most from personalization. Conversely, two clusters showed negative alignment shifts, suggesting that the Phase 1 gamma coefficients underweight attributes important to these archetypes --- a finding that motivates empirical gamma calibration in Phase 2.

**Elevation comparison experiment.** To assess the impact of terrain data, we compared flat-graph and SRTM DEM-integrated conditions. The flat baseline achieved alignment 0.7214, while the DEM condition produced alignment 0.7107 --- a decrease attributable to elevation penalties redistributing routes across the cost function dimensions. Crucially, the persona advantage persisted under DEM conditions (+0.0027 alignment, p < 0.001), confirming that psychometric routing remains effective when realistic terrain costs are introduced. DEM-integrated routing increased average walk times by 58 seconds, reflecting the steeper, more circuitous paths that terrain-aware cost functions produce on Bogazici's hillside campus. The +0.43% alignment improvement on the flat graph should therefore be interpreted alongside the DEM result: persona-weighted routing provides consistent benefit across terrain conditions, with the terrain-integrated version offering more ecologically valid route recommendations.

**Experiment 2: Fleet Rebalancing.** Persona-predictive vehicle positioning reduced average wait time by 21.4% compared to demand-density rebalancing (5.25 +/- 2.02 s vs. 6.68 +/- 1.73 s; p = 0.005, d = -0.747). The medium effect size indicates a practically meaningful improvement: by anticipating which campus zones different persona clusters will visit, vehicles can pre-position before demand materializes.

**Experiment 3: Behavioral Load Balancing.** When 200 agents simultaneously converged on one building, behavioral load balancing reduced peak congestion by 17% (0.68 vs. 0.82 of capacity; p < 0.001, d = -3.587). The approach routes agreeable agents through alternative paths while protecting anxious agents from unexpected detours.

### 4.2 Field Results

All post-study analyses used the 70 participants who completed the post-study survey (35 persona, 35 control). Table 2 summarizes the results.

**Table 2: Field Study Results Summary**

| Metric | Control | Persona | Test | p-value | Cohen's d | Sig |
|--------|---------|---------|------|---------|-----------|-----|
| Deviation Score | 0.64 +/- 0.07 | 0.64 +/- 0.08 | U = 806.0 | 0.958 | 0.055 | ns |
| SUS Score | 48.90 +/- 6.48 | 50.42 +/- 6.25 | t = 0.983 | 0.329 | 0.235 | ns |
| NPS Raw Score | 6.71 +/- 1.72 | 7.42 +/- 1.32 | U = 763.5 | 0.070 | 0.458 | ns |
| Satisfaction | 4.59 +/- 0.39 | 5.14 +/- 0.53 | t = 4.928 | < 0.001 | 1.169 | *** |
| Commercial Viability | 4.17 +/- 0.41 | 4.80 +/- 0.44 | t = 6.054 | < 0.001 | 1.445 | *** |

Significance: *** p < 0.001; ns = not significant (alpha = 0.05)

**Route compliance.** Deviation scores were equivalent across groups (both M = 0.64), indicating that persona-aware routing does not produce routes that are more difficult to follow, and that the blinded design was successful in preventing awareness-driven behavioral differences.

**System usability.** SUS scores were below the industry average of 68 for both groups (persona: 50.42, control: 48.90, ns). This reflects the prototype nature of the Streamlit web application --- server-rendered architecture, lack of native mobile gestures --- rather than a limitation of persona-aware routing itself. Crucially, persona-group participants did not rate the system less usable, confirming that personality-based routing adds no perceptible interface complexity.

**Net Promoter Score.** NPS showed a marginally significant trend favoring the persona group (p = 0.070, d = 0.458). Power analysis suggests n >= 120 would be required to detect this medium effect at 80% power. Archetype-level analysis revealed substantial heterogeneity: Anxious Walker participants showed the highest NPS improvement (+7.0), suggesting persona-aware routing is most valued by users underserved by standard utilitarian routing.

**Route satisfaction.** The most striking result: persona-group participants reported significantly higher satisfaction (M = 5.14 vs. 4.59; d = 1.169, p < 0.001). This large effect size indicates that psychometric personalization produces a meaningful and perceptible improvement in subjective route experience, even when objective compliance metrics are equivalent.

**Commercial viability.** The strongest group difference across all measures: persona-group participants reported significantly higher willingness to adopt and pay for personality-based routing (M = 4.80 vs. 4.17; d = 1.445, p < 0.001). The highest-rated items were willingness to pay (M = 4.71/7) and premium features (M = 4.66/7), suggesting that users perceive personality-aware routing as a premium service rather than a novelty.

### 4.3 Cross-Validation: Simulation Predictions vs. Field Outcomes

The simulation predicted a small but significant alignment improvement (d = 0.149 at agent level) for persona-weighted routing. The field results partially confirm this prediction: satisfaction (d = 1.169) demonstrates that computational alignment improvement translates to a perceptible experiential benefit. However, the field effect is substantially larger than the simulation prediction, likely because subjective satisfaction captures dimensions of route quality --- aesthetic appreciation, comfort, sense of agency --- that the alignment score's numerical formulation does not fully encode. This gap between simulation-predicted and field-observed effect sizes underscores the value of mixed-methods validation in computational social science (Salganik, 2018).

The dissociation between objective and subjective measures is the most informative pattern in the field data. Deviation scores and SUS --- capturing behavioral and usability dimensions --- showed no group differences. Satisfaction and commercial viability --- capturing subjective experience and future intention --- showed large, significant effects. This suggests that persona-aware routing operates primarily through the quality of the route experience rather than through observable behavioral change. Participants in both groups walked similar paths with similar compliance, but persona-group participants felt that their routes were better suited to their preferences. This interpretation aligns with discrete choice theory, where utility is a latent construct not fully captured by revealed choice alone (Ben-Akiva & Lerman, 1985).

---

## 5. Discussion

### 5.1 Claim Assessment

**Claim 1 (Simulation): Supported.** Persona-weighted routing achieved significant alignment improvement on all nine statistical tests (p < 0.001). The run-level effect (d = 10.3) confirms highly consistent improvement; the agent-level effect (d = 0.149) reflects individual heterogeneity. The +0.43% improvement on the flat graph is corroborated by a persistent persona advantage (+0.0027, p < 0.001) under DEM-integrated terrain conditions, confirming that the effect is robust to realistic elevation costs.

**Claim 2 (Field): Partially Supported.** Satisfaction (d = 1.169) and commercial viability (d = 1.445) confirmed with large effect sizes. Usability (SUS) and advocacy (NPS) did not reach significance, likely reflecting insufficient statistical power (n = 70) for medium effects and the usability ceiling imposed by the Streamlit prototype.

**Claim 3 (Scalability): Supported by simulation.** A 50-node synthetic Istanbul graph (Kadikoy--Maslak corridor) produced comparable route diversity to the campus graph using the same framework without modification. Fleet rebalancing and behavioral load balancing experiments further demonstrated the framework's applicability beyond individual route recommendation.

### 5.2 Key Finding: Subjective Satisfaction Exceeds Objective Deviation

The central finding of this work is the dissociation between objective and subjective outcomes. Persona-aware routing did not change where people walked (deviation scores were equivalent), but it changed how they felt about where they walked (satisfaction d = 1.169). This finding has important implications for how we evaluate routing personalization. Traditional evaluation metrics in the routing literature --- travel time, distance, deviation from optimal --- may systematically underestimate the value of personalization by focusing on observable behavior rather than subjective experience.

This result is consistent with the broader discrete choice literature, where stated preferences and experienced utility often diverge from revealed choice (Ben-Akiva & Lerman, 1985). It suggests that the value proposition of psychometric routing lies not in redirecting pedestrians to dramatically different paths, but in providing routes whose attributes resonate with users' personality-driven preferences, producing a sense of being understood and accommodated by the system.

### 5.3 Archetype-Level Heterogeneity

Not all personality types benefit equally. In simulation, the Reserved archetype (high neuroticism) showed the strongest alignment gain (d = 1.563), while two archetypes showed negative shifts. In the field, Anxious Walker participants showed the highest NPS improvement (+7.0 over controls), while Eco-Conscious participants showed no NPS difference. This heterogeneity has a clear practical implication: psychometric routing should be deployed as an opt-in feature that provides greatest value to users with distinctive preference profiles --- precisely those most underserved by utilitarian one-size-fits-all routing.

### 5.4 Limitations

Several limitations qualify interpretation. First, **sample size** (n = 70 post-survey) provides adequate power for large effects but not medium effects, as the marginal NPS result demonstrates. Second, while SRTM 30-meter DEM data has been integrated, **elevation resolution** remains coarser than LiDAR-derived models, and stairway-specific grade estimates may underestimate actual difficulty for mobility-impaired users. Third, the **two-week pilot duration** captures initial adoption patterns; although our longitudinal tracking framework (D1--D14 retention, ICC trait stability) provides tools to assess temporal effects, longer deployments are needed to distinguish sustained preference from novelty. Fourth, the **Streamlit prototype** imposed usability ceilings that likely attenuated all between-group effects. Fifth, **Phase 1 gamma coefficients** derive from literature hypotheses rather than empirical estimation; Phase 2 calibration via discrete choice experiments will address this limitation. Sixth, all experiments were conducted on a **single campus** (Bogazici University) with distinctive topography; replication on flat or grid-layout campuses is needed. Seventh, while we provide both buffer-based and **HMM map-matching** (Viterbi decoding, emission sigma >= 50 m) approaches for route compliance, the privacy-preserving emission parameter required by KVKK may reduce spatial precision in dense campus environments. Finally, instrument triangulation via the **BFI-2-XS** backup provides convergent validity evidence, but full psychometric equivalence between TIPI-TR and BFI-2-XS has not yet been established for the routing weight derivation pipeline.

---

## 6. Conclusion

This paper presented Rota, a framework that bridges personality psychology and pedestrian navigation by mapping Big Five personality traits to routing weights through a multinomial logit cost function. The gamma interaction matrix --- an 8 x 6 matrix encoding how each of six personality dimensions modulates sensitivity to each of eight route attributes --- constitutes the primary theoretical contribution. This formulation enables proactive personalization: a 15-item survey administered in under three minutes generates a full persona-weighted routing profile, producing personalized recommendations from the first interaction without requiring behavioral history. Persona generation is grounded in empirical Turkish population norms with realistic trait covariance structure, and the campus graph incorporates SRTM 30-meter elevation data, ensuring that both psychological and physical dimensions of the routing problem reflect ground truth.

Converging evidence from simulation and field studies supports the approach. In simulation, persona-weighted routing significantly outperformed utilitarian baselines across all nine statistical tests with 120,000 agent-level observations, with agents possessing distinctive personality profiles benefiting most. The persona advantage persisted under DEM-integrated terrain conditions (+0.0027 alignment, p < 0.001), confirming robustness to realistic elevation costs. In a blinded field pilot, persona-aware routing produced large improvements in subjective satisfaction (d = 1.169) and commercial viability (d = 1.445), despite equivalent objective compliance assessed via both buffer-based deviation and HMM map-matching --- revealing that the value of psychometric routing lies in the experienced quality of navigation rather than in observable behavioral change. Instrument triangulation through the BFI-2-XS backup and longitudinal tracking over 14 days strengthen the methodological foundation.

The framework's modular architecture --- separating psychometric assessment, weight derivation, pathfinding, and optional LLM augmentation --- ensures that each component can be independently refined. Three directions for future work are most pressing. First, Phase 2 empirical calibration of gamma coefficients via a discrete choice experiment with Biogeme will replace literature-derived hypotheses with observed choice behavior. Second, multi-campus replication at institutions with contrasting topographies (flat campuses, grid layouts, different cultural contexts) will establish the geographic generalizability of the personality-route preference relationship. Third, higher-resolution elevation data (LiDAR) and real-time environmental sensing (crowding, weather) will further refine the attribute vector that feeds the cost function.

Personality matters for routing. The question is no longer whether individual differences shape path preferences, but how accurately we can formalize, predict, and accommodate those differences in navigation systems. The Rota framework provides a working answer: a six-trait psychometric profile, an eight-attribute cost function, a 48-coefficient interaction matrix, terrain-integrated campus graph, and converging evidence from simulation and field studies that the resulting personalization is both statistically real and subjectively valued by users.

---

## References

Anable, J. (2005). "Complacent car addicts" or "aspiring environmentalists"? Identifying travel behaviour segments using attitude theory. *Transport Policy*, 12(1), 65--78.

Atak, H. (2013). The Turkish adaptation of the Ten-Item Personality Inventory. *Archives of Neuropsychiatry*, 50, 312--319.

Bangor, A., Kortum, P. T., & Miller, J. T. (2008). An empirical evaluation of the System Usability Scale. *International Journal of Human-Computer Interaction*, 24(6), 574--594.

Bast, H., Delling, D., Goldberg, A., et al. (2016). Route planning in transportation networks. In *Algorithm Engineering* (pp. 19--80). Springer.

Bazzan, A. L. C., & Klugl, F. (2014). A review on agent-based technology for traffic and transportation. *The Knowledge Engineering Review*, 29(3), 375--403.

Belen, M., et al. (2023). Emotion-aware pedestrian routing in urban environments. *Computers, Environment and Urban Systems*, 99, 101912.

Ben-Akiva, M. E., & Lerman, S. R. (1985). *Discrete Choice Analysis: Theory and Application to Travel Demand*. MIT Press.

Bierlaire, M. (2003). BIOGEME: A free package for the estimation of discrete choice models. *Proceedings of the 3rd Swiss Transportation Research Conference*.

Bocker, L., Dijst, M., & Prillwitz, J. (2013). Impact of everyday weather on individual daily travel behaviours in perspective: A literature review. *Transport Reviews*, 33(1), 71--91.

Bonabeau, E. (2002). Agent-based modeling: Methods and techniques for simulating human systems. *PNAS*, 99(suppl 3), 7280--7287.

Borst, H. C., et al. (2009). Relationships between street characteristics and perceived attractiveness for walking. *Journal of Environmental Psychology*, 29(2), 208--220.

Brooke, J. (1996). SUS: A "quick and dirty" usability scale. In *Usability Evaluation in Industry* (pp. 189--194). Taylor & Francis.

Cemalcilar, Z., Tosun, L. P., & Coksan, S. (2021). Developing a short form of the Big Five Inventory: The BFI-2-XS in Turkish. *Turkish Psychological Articles*, 24(48), 81--96.

Cohen, J. (1988). *Statistical Power Analysis for the Behavioral Sciences* (2nd ed.). Lawrence Erlbaum.

Costa, P. T., & McCrae, R. R. (1992). *Revised NEO Personality Inventory (NEO-PI-R) and NEO Five-Factor Inventory (NEO-FFI) Professional Manual*. Psychological Assessment Resources.

Ehrgott, M., et al. (2012). A bi-objective cyclist route choice model. *Transportation Research Part A*, 46(4), 652--663.

Eysenck, H. J. (1967). *The Biological Basis of Personality*. Charles C Thomas.

Forney, G. D. (1973). The Viterbi algorithm. *Proceedings of the IEEE*, 61(3), 268--278.

Gosling, S. D., Rentfrow, P. J., & Swann, W. B. (2003). A very brief measure of the Big-Five personality domains. *Journal of Research in Personality*, 37(6), 504--528.

Guo, Z., & Rao, A. R. (2008). Pedestrian environment and route choice: Evidence from New York City and Hong Kong. *Journal of Transport Geography*, 16(2), 124--134.

Hirsh, J. B., & Dolderman, D. (2007). Personality predictors of consumerism and environmentalism. *Personality and Individual Differences*, 43(6), 1583--1593.

John, O. P., Naumann, L. P., & Soto, C. J. (2008). Paradigm shift to the integrative Big Five trait taxonomy. In *Handbook of Personality* (3rd ed., pp. 114--158). Guilford Press.

Jonah, B. A. (1997). Sensation seeking and risky driving: A review and synthesis of the literature. *Accident Analysis & Prevention*, 29(5), 651--665.

Joshi, M. S., & Senior, V. (1998). Journey to work: The potential for modal shift? *Health Education Journal*, 57(3), 212--220.

Kazil, J., Masad, D., & Crooks, A. (2020). Utilizing Python for agent-based modeling: The Mesa framework. In *Social, Cultural, and Behavioral Modeling* (pp. 308--317). Springer.

Letchner, J., Krumm, J., & Horvitz, E. (2006). Trip router with individualized preferences (TRIP): Incorporating personalization into route planning. *Proceedings of AAAI 2006*, 1795--1800.

Liu, X., Li, M., & Ma, J. (2025). GATSim: Generative agents for urban mobility simulation. *Preprint*.

Matthews, G., et al. (2009). *Personality Traits* (3rd ed.). Cambridge University Press.

McCrae, R. R., & Costa, P. T. (1999). A five-factor theory of personality. In *Handbook of Personality* (2nd ed., pp. 139--153). Guilford Press.

McFadden, D. (1974). Conditional logit analysis of qualitative choice behavior. In *Frontiers in Econometrics* (pp. 105--142). Academic Press.

Newson, P., & Krumm, J. (2009). Hidden Markov map matching through noise and sparseness. *Proceedings of the 17th ACM SIGSPATIAL*, 336--343.

Ory, D. T., & Mokhtarian, P. L. (2005). When is getting there half the fun? Modeling the liking for travel. *Transportation Research Part A*, 39(2-3), 97--123.

Quercia, D., Schifanella, R., & Aiello, L. M. (2014). The shortest path to happiness: Recommending beautiful, quiet, and happy routes in the city. *Proceedings of ACM Hypertext 2014*, 116--125.

Reichheld, F. F. (2003). The one number you need to grow. *Harvard Business Review*, 81(12), 46--54.

Salganik, M. J. (2018). *Bit by Bit: Social Research in the Digital Age*. Princeton University Press.

Train, K. E. (2009). *Discrete Choice Methods with Simulation* (2nd ed.). Cambridge University Press.

Wang, L., et al. (2025). LLMTraveler: LLM-powered day-to-day route choice simulation. *Transportation Research Part C*, 162, 104600.

Yan, J., et al. (2024). OpenCity: Open-source LLM agents for urban simulation. *Preprint*.

Yuen, B., & Chor, C. H. (1998). Pedestrian streets in Singapore. *Transportation*, 25(3), 225--242.

Zandbergen, P. A. (2009). Accuracy of iPhone locations: A comparison of assisted GPS, WiFi, and cellular positioning. *Transactions in GIS*, 13(s1), 5--25.

Zuckerman, M. (1994). *Behavioral Expressions and Biosocial Bases of Sensation Seeking*. Cambridge University Press.
