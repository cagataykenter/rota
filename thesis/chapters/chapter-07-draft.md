# Chapter 7: Discussion, Future Work, and Conclusion

## 7.1 Discussion of Core Results

This chapter synthesizes the empirical findings from Chapters 5 and 6, evaluates the three central claims of the thesis, identifies limitations, and outlines directions for future research. The chapter concludes with a summary of contributions.

The thesis advanced three claims: (1) persona-weighted routing produces statistically significant alignment improvement over utilitarian baselines, (2) persona-aware routes increase user satisfaction in a field setting, and (3) the framework generalizes beyond a single campus. We evaluate each claim against the accumulated evidence.

### 7.1.1 Claim 1: Persona-Weighted Routing Improves Alignment (Simulation)

The simulation campaign described in Chapter 5 provides strong support for this claim. Across 30 independent runs with 2,000 synthetic agents, persona-weighted routing achieved a mean alignment score of 0.7245 compared to 0.7214 for the utilitarian baseline, representing a +0.43% improvement (Table 5.1). All nine statistical tests were significant at p < 0.001.

The magnitude of the effect warrants careful interpretation. At the run level, Cohen's d = 10.3 indicates an enormous and highly consistent effect: persona-weighted routing reliably outperforms the baseline in every simulation run. At the agent level, however, d = 0.149 reflects a small effect, attributable to the substantial heterogeneity in how individual agents benefit from personalization. This dual-level analysis reveals that the intervention is consistent in direction but modest in magnitude for any given agent.

Per-cluster analysis (Section 5.2) provides additional nuance. The Reserved archetype---characterized by high neuroticism and low sensation seeking---benefits most strongly from personalization (d = 1.563), confirming the theoretical prediction that agents with distinctive preference profiles stand to gain more from persona-weighted routing. Conversely, the Cautious and Thrill-Seeking clusters exhibited negative alignment shifts (d = -0.007 and d = -0.006, respectively), suggesting that the Phase 1 literature-derived gamma coefficients underweight attributes critical to these archetypes. This finding underscores the importance of Phase 2 empirical calibration via discrete choice experiments (Section 4.4.2).

A critical limitation constrains the observed effect size: the absence of SRTM elevation data from the campus graph. Bogazici University's terrain ranges from sea level to approximately 120 meters, with 54 stairway edges (Section 3.2.4). Without elevation differentiation, the cost function cannot distinguish between flat and steep routes, directly limiting the discriminative power for elevation-sensitive archetypes such as the Explorer and the Anxious Walker. We therefore interpret the +0.43% improvement as a lower bound on the achievable alignment gain.

**Verdict**: Claim 1 is **SUPPORTED** with a modest but statistically significant effect size, bounded below by incomplete terrain data.

### 7.1.2 Claim 2: Persona-Aware Routes Increase User Satisfaction (Field)

The two-week field pilot with 70 Bogazici University students (Chapter 6) provides partial support for this claim. Satisfaction, measured via a 7-point Likert scale, showed a large and significant advantage for the persona-aware condition (d = 1.169, p < 0.001). Commercial viability ratings---participants' willingness to use and pay for personality-based routing---were similarly strong (d = 1.445, p < 0.001), with mean ratings of 4.71/7 for willingness to pay and 4.66/7 for premium feature support.

However, two standardized usability instruments yielded inconclusive results. The System Usability Scale (SUS) showed a favorable trend for the persona condition, but the difference did not reach significance at the conventional alpha = 0.05 threshold. Similarly, Net Promoter Score (NPS) was marginal (p = 0.07, d = 0.458), falling just short of significance. These null results may reflect insufficient statistical power: with n = 70, the study was adequately powered only to detect medium-to-large effects (d >= 0.5) on these secondary measures.

The divergence between the satisfaction and usability results admits a plausible interpretation. Satisfaction captures the subjective experience of receiving personality-attuned recommendations, which participants found meaningfully different. SUS and NPS, by contrast, measure the overall system experience including interface design, response latency, and navigational clarity---factors that were held constant across conditions and thus diluted the persona-specific signal.

**Verdict**: Claim 2 is **PARTIALLY SUPPORTED**. Satisfaction and commercial viability are confirmed with large effect sizes; usability and advocacy effects require a larger sample.

### 7.1.3 Claim 3: The Framework Generalizes Beyond a Single Campus (Scalability)

Three feasibility proofs presented in Section 5.5 provide simulation-based evidence for generalizability.

First, the Istanbul scalability proof (Section 5.5.1) constructed a 50-node synthetic graph covering the Kadikoy--Maslak corridor with 146 annotated edges. Applying the same persona-weighted routing framework to 500 test personas produced 5 unique routes across 4 origin-destination pairs, a level of route diversity comparable to the campus graph. This result demonstrates that the MNL cost function and persona-weighted A* algorithm transfer to city-scale networks without architectural modification.

Second, the fleet rebalancing experiment (Section 5.3) showed that persona-predictive vehicle positioning reduces average wait time by 21.4% relative to demand-density rebalancing (d = -0.747, p = 0.005). This medium-effect-size improvement suggests that personality-based demand forecasting has practical value for fleet operations beyond pedestrian routing.

Third, the behavioral load balancing experiment (Section 5.4) demonstrated a 17% reduction in peak congestion (0.82 to 0.68 of capacity, d = -3.587) by leveraging persona-specific behavioral tendencies---routing agreeable agents through alternative paths while protecting anxious agents from unexpected detours.

Taken together, these results indicate that the psychometric routing framework extends naturally to fleet management and congestion control, and that the graph-theoretic representation scales to city-level networks.

**Verdict**: Claim 3 is **SUPPORTED** by simulation evidence. Real-world validation at city scale remains a necessary next step.

---

## 7.2 Limitations

The findings reported in this thesis are subject to seven principal limitations, which we organize by threat category.

**1. Absent elevation data.** The SRTM 30m DEM tile (N41E029) was not integrated into the campus graph at the time of simulation experiments. All elevation-related attributes---grade, stairway penalty, elevation gain---default to zero. This constraint directly suppresses persona differentiation for elevation-sensitive archetypes and places a ceiling on the observable alignment improvement. The terrain profile of Bogazici University, with its 120-meter elevation range and 54 stairway edges, is precisely the kind of environment where elevation-aware routing should produce the largest personalization gains. The +0.43% alignment improvement should therefore be interpreted as a conservative lower bound.

**2. Synthetic agents versus real humans.** The simulation campaign uses 2,000 synthetic agents whose personality distributions are drawn from multivariate normal distributions calibrated to Turkish university population norms (Section 3.5.4). While the five resulting clusters align with theoretically expected archetypes, real personality distributions may exhibit skewness, multimodality, or cultural specificities not captured by synthetic generation. The field pilot partially addresses this concern, but with a smaller and self-selected sample (n = 70).

**3. Campus scale.** All experiments were conducted on the Bogazici University campus graph (740 nodes, 1,892 edges). Although the Istanbul feasibility proof (Section 5.5.1) demonstrates architectural transferability, city-scale deployment introduces challenges not present at campus scale: heterogeneous transport modes, dynamic traffic conditions, and graphs orders of magnitude larger. The computational cost of persona-weighted A* on a city graph with tens of thousands of edges has not been empirically benchmarked.

**4. TIPI-TR instrument length.** The TIPI Turkish adaptation is a 10-item short-form measure with reliability coefficients of alpha = .81--.86 (Atak, 2013). While this is the highest reported reliability for any TIPI adaptation worldwide, it remains below the full BFI-44 (alpha > .85 on all subscales). Measurement error in personality assessment propagates through the MNL weight derivation, potentially attenuating the observed persona-route alignment. The BFI-2-XS backup instrument (Section 4.2.1) offers a partial mitigation if deployed in future studies.

**5. GPS deviation proxy.** The field pilot estimated route compliance using proxy metrics---path straightness and speed coefficient of variation---rather than precise GPS-to-route matching with a geographic buffer. True deviation scoring, defined as D = 1 - (|GPS intersection Buffer| / |GPS|) in the project glossary, requires continuous GPS traces at sub-10-meter accuracy, which was not feasible under the KVKK spatial cloaking requirement of 50--100 meters (ADR-006). This proxy introduces measurement noise in behavioral compliance estimates.

**6. Pilot duration.** The field study spanned two weeks, sufficient to detect immediate satisfaction effects but inadequate for assessing long-term adoption, habituation, or behavioral change. Whether personality-based routing sustains its satisfaction advantage over months of use, or whether novelty effects dominate the initial response, remains an open empirical question.

**7. Single campus.** Despite the Istanbul feasibility proof, all empirical validation---both simulation and field---was conducted at Bogazici University. Geographic generalizability to campuses with different topographies (flat campuses, grid-layout campuses, campuses without significant pedestrian networks) or cultural contexts (non-Turkish populations) has not been established.

---

## 7.3 Feasibility Proof: Istanbul Scalability

The Istanbul scalability proof extends the psychometric routing framework from a campus network to a metropolitan corridor. A synthetic 50-node graph was constructed representing the Kadikoy--Maslak transit corridor, one of Istanbul's busiest commuter axes spanning approximately 25 kilometers across the Bosphorus. The graph comprises 146 edges annotated with the same eight attributes used in the campus model: travel time, scenic score, elevation gain, reliability, carbon emission, crowding level, weather exposure, and safety lighting.

Four origin-destination pairs were defined spanning distinct segments of the corridor: Kadikoy--Besiktas (cross-continental ferry corridor), Besiktas--Levent (coastal-to-business district), Levent--Maslak (business district continuum), and Kadikoy--Maslak (end-to-end). For each OD pair, four canonical persona types were tested---the Efficient Commuter, the Explorer, the Anxious Walker, and the Eco-Conscious---yielding 16 routing queries.

The framework produced 5 unique routes across the 4 OD pairs, demonstrating that persona-weighted cost differentiation generates meaningful route diversity even on a coarser graph. This diversity is comparable to the campus result despite the Istanbul graph having approximately 15 times fewer nodes per unit area, suggesting that the MNL cost function's discriminative power is robust to graph resolution.

The primary finding is architectural: the persona-weighted A* algorithm, the MNL weight derivation, and the eight-attribute cost function require no modification to operate on a city-scale graph. The same WeightConfig, the same gamma matrix, and the same pathfinding engine transfer directly. What changes at city scale is the graph itself---its size, its attribute quality, and its dynamic properties---not the psychometric routing logic.

---

## 7.4 Feasibility Proof: Serendipity Engine

The serendipity engine explores whether personality data can enable a secondary social function: matching compatible co-walkers for shared campus journeys. Post-hoc analysis of the simulation data examined all agent pairs for two compatibility criteria: Big Five cosine similarity exceeding 0.7 and shared departmental affiliation.

Among 500 sampled agents, 99.95% of pairs meeting the similarity threshold were genuinely compatible when validated against archetype membership---that is, matched agents belonged to compatible archetype pairings. The natural match rate, defined as compatible agents departing within a 3-minute window on overlapping routes, was 3.1% of all trips. An additional pool of nudge-convertible matches---agents whose departures could be shifted by 1--3 minutes without violating schedule constraints---roughly doubled the available match pool.

The serendipity engine's most theoretically interesting property is its capacity to generate cross-department matches. Because compatibility is defined on personality traits rather than organizational membership, matched pairs frequently span disciplinary boundaries. This mechanism operationalizes Granovetter's (1973) "strength of weak ties" theory: personality-compatible strangers from different departments represent bridging social capital that traditional departmental social structures do not facilitate.

Implementation would require an opt-in design with strong privacy safeguards. Users would need to consent explicitly to social matching, and the matching algorithm would operate on anonymized trait vectors rather than raw survey responses. Under the KVKK compliance framework (ADR-006), this is achievable through the existing pseudonymization and k-anonymity layers, but would require additional ethics board review.

---

## 7.5 Feasibility Proof: M2M Vehicle Bidding

The machine-to-machine (M2M) vehicle bidding experiment examined whether psychometric profiles can improve the assignment of shared vehicles to riders. Three allocation strategies were compared across 30 runs with 10 vehicles and 50 users (Section 5.5.3).

Centralized dispatch, the baseline strategy, assigns the nearest available vehicle to each request, achieving an alignment score of 0.610 with the lowest average wait time (78.6 seconds). Blind bidding allows vehicles to bid on requests based on proximity and availability, producing comparable alignment (0.603) at slightly higher wait time (88.8 seconds). Psychometric bidding augments the bid function with a persona-compatibility term, matching vehicle characteristics (e.g., quiet interior, scenic route capability) to rider personality profiles.

The psychometric strategy achieved an alignment score of 0.909---a 49% improvement over centralized dispatch---at the cost of a 45% increase in average wait time (113.8 versus 78.6 seconds). This trade-off is characteristic of multi-objective optimization: maximizing personality-route alignment conflicts with minimizing wait time. The practical implication is that psychometric bidding is most valuable in contexts where users prefer a personality-compatible travel experience over minimal delay---a preference confirmed by the field pilot's commercial viability ratings (Section 7.1.2).

All three strategies achieved perfect vehicle utilization (1.00) and zero Gini coefficient, indicating that the assignment remains equitable regardless of the matching criterion. This result alleviates a potential concern that psychometric matching might systematically disadvantage certain personality types by directing desirable vehicles toward preferred archetypes.

---

## 7.6 Institutional and Commercial Pathways

The findings from this thesis suggest several pathways for institutional adoption and commercial deployment.

**University mobility planning.** The campus administration dashboard prototype demonstrates how personality-aggregated mobility data can inform infrastructure decisions: identifying corridors where anxious walkers cluster (candidates for improved lighting), routes preferred by explorers (candidates for scenic preservation), and congestion hotspots amenable to behavioral load balancing. The 17% peak congestion reduction (Section 5.4) represents a tangible benefit for campus facilities management.

**Transit authority integration.** The fleet rebalancing experiment (Section 5.3) shows that persona-predictive vehicle positioning can reduce wait times by over 20%. For campus shuttle systems and, by extension, municipal transit fleets, this translates to improved service quality without additional vehicles. The Istanbul feasibility proof (Section 7.3) confirms that the framework architecture supports the graph scale required for transit authority deployment.

**Smart city platform.** The combination of city-scale routing, fleet optimization, and behavioral load balancing constitutes a comprehensive mobility intelligence layer. Istanbul, with its 16-million population and severe traffic congestion, represents a high-impact deployment context. The psychometric approach offers a complementary signal to traditional demand modeling, capturing individual preference heterogeneity that aggregate models cannot represent.

**Commercial viability.** Field pilot participants expressed willingness to pay for personality-based routing (mean 4.71/7) and support for premium features (mean 4.66/7). These ratings, combined with the large effect size on commercial viability (d = 1.445), suggest that a freemium model---basic routing free, persona-aware recommendations premium---could sustain a commercial product. However, such deployment requires careful navigation of privacy regulations. Under both KVKK (Turkish data protection law) and GDPR, personality data qualifies as sensitive personal information requiring explicit consent, purpose limitation, and robust anonymization. The five-layer anonymization architecture described in ADR-006 provides a foundation, but commercial deployment would necessitate formal data protection impact assessments and potentially a data protection officer.

---

## 7.7 Future Work

Seven research directions emerge from the limitations and feasibility proofs discussed above.

**1. SRTM elevation integration.** The most immediate technical priority is integrating SRTM 30m DEM data into the campus graph. Given that Bogazici University's 120-meter elevation range and 54 stairway edges represent the strongest source of route differentiation, this integration is expected to substantially increase the alignment improvement from persona-weighted routing. The infrastructure for elevation data is already implemented in the graph pipeline (Section 3.2.4); what remains is data acquisition and validation.

**2. Larger field study with GPS route matching.** A field study with n >= 200 participants would provide adequate statistical power to detect the medium effects observed for SUS and NPS, and would enable true GPS-based deviation scoring. This study should employ continuous GPS logging at sub-10-meter accuracy, with participant consent for fine-grained location data under appropriate KVKK safeguards. A 4-week duration would partially address the habituation concern raised in Section 7.2.

**3. Phase 2 MNL calibration.** The transition from literature-derived to empirically estimated gamma coefficients constitutes the central methodological advance planned for Phase 2. A discrete choice experiment (DCE) survey will present participants with paired route alternatives varying systematically across the eight cost attributes. Responses will be analyzed using Biogeme (Bierlaire, 2003) to estimate the gamma interaction matrix from observed choice behavior rather than theoretical hypotheses. This calibration is expected to correct the underweighting observed for the Cautious and Thrill-Seeking archetypes (Section 7.1.1).

**4. Multi-campus deployment.** Replicating the study at Istanbul Technical University (ITU) and Middle East Technical University (METU) would test geographic and institutional generalizability. ITU's Ayazaga campus offers a contrasting topology---flatter terrain, grid layout---while METU's Ankara campus introduces a different climatic context. Cross-campus comparison would reveal which aspects of the personality-route relationship are universal versus campus-specific.

**5. City-scale pilot in Istanbul.** Building on the Kadikoy--Maslak feasibility proof (Section 7.3), a city-scale pilot would integrate persona-weighted routing with Istanbul's public transit network (metro, ferry, bus) via the Istanbul Metropolitan Municipality's open data APIs. This pilot would test whether the MNL cost function maintains its discriminative power on multi-modal journeys and graphs with tens of thousands of edges.

**6. LLM re-ranking with real-time context.** The LLM agent architecture described in Chapter 4 supports real-time contextual re-ranking---adjusting route recommendations based on current weather, campus events, construction closures, and time-of-day conditions. A controlled experiment comparing deterministic-only routing with LLM-augmented routing would quantify the added value of qualitative context and establish whether the additional API latency and cost are justified by improved user satisfaction.

**7. Longitudinal behavioral study.** The most ambitious future direction is a semester-long study examining whether personality-based routing changes walking behavior over time. Key questions include: Do users walk more when receiving personality-attuned route suggestions? Does route compliance increase or decrease with habituation? Do personality-route alignment scores predict long-term app retention? Such a study would bridge the gap between the short-term satisfaction effects documented in this thesis and the sustained behavioral change that defines public health impact.

---

## 7.8 Conclusion

This thesis set out to investigate whether personality traits can meaningfully inform pedestrian routing decisions. The answer, supported by converging evidence from simulation experiments and a field pilot, is affirmative---with important qualifications.

The core technical contribution is the MNL cost function C(r, p) = Sigma_k beta_k(p) . f_k(r), which maps a six-dimensional psychometric profile (OCEAN + sensation seeking) to an eight-dimensional route attribute space via a personality-attribute interaction matrix gamma. This formulation provides a principled, interpretable, and empirically calibratable mechanism for translating psychological theory into routing behavior. The literature-derived Phase 1 coefficients already produce statistically significant alignment improvements (9/9 tests at p < 0.001), and the planned Phase 2 empirical calibration via discrete choice experiments promises to strengthen the personality-route mapping.

The simulation campaign validated the approach at scale: 2,000 agents, 30 runs per condition, 120,000 agent-level observations. The persona-weighted condition consistently outperformed the utilitarian baseline on alignment, with per-cluster analysis revealing that agents with distinctive personality profiles---particularly the Reserved archetype---benefit most from personalization. Complementary experiments demonstrated the framework's applicability to fleet rebalancing (-21.4% wait time) and behavioral load balancing (-17% peak congestion), extending the psychometric approach beyond individual route recommendation to system-level mobility management.

The field pilot confirmed that the simulated alignment improvements translate to measurable user satisfaction in a real campus setting. Participants in the persona-aware condition reported significantly higher satisfaction (d = 1.169) and commercial viability ratings (d = 1.445), indicating both experiential value and market potential. The marginal NPS result (p = 0.07) and non-significant SUS difference point toward the need for larger samples and longer study durations.

Three feasibility proofs extended the framework's demonstrated scope. The Istanbul scalability proof showed that the routing architecture transfers to city-scale networks without modification. The serendipity engine revealed an unexpected social application of personality data, enabling compatible co-walker matching at a 3.1% natural rate. The M2M vehicle bidding experiment demonstrated that psychometric matching can achieve 49% higher rider-vehicle alignment than centralized dispatch.

Taken together, these contributions establish a novel bridge between transport psychology and intelligent navigation systems. The thesis demonstrates that the Big Five personality model, operationalized through a validated Turkish instrument and formalized via multinomial logit, can produce routing recommendations that are both statistically distinguishable from generic alternatives and subjectively preferred by users. The framework's modular architecture---separating psychometric assessment, weight derivation, pathfinding, and optional LLM augmentation---ensures that each component can be independently refined as better instruments, larger datasets, and more powerful models become available.

The limitations of this work are real and clearly bounded: absent elevation data constrains the effect size, synthetic agents approximate but do not replicate human personality distributions, and a two-week pilot on a single campus cannot establish long-term behavioral impact or geographic generalizability. These limitations define the research agenda for future work rather than undermining the core finding: personality matters for routing, and we now have a working framework to act on that insight.
