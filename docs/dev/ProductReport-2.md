FEASIBILITY PROOFS
────────────────────────────────────────
Lab-Scale Proof-of-Concept Experiments
for Deferred Platform Capabilities

Supplement to: Psychometric Mobility Execution Architecture

Proving future claims are possible — without building them fully
Additional effort: ~12–15 days total across the 6-month timeline

February 2026

The Strategic Logic
Your thesis committee will ask: “You claim these extensions are viable—where is your evidence?” A “Future Work” chapter filled only with speculation is weak. A “Future Work” chapter backed by preliminary feasibility experiments is strong.
The approach: For each deferred capability, we design a minimal lab-scale experiment that runs entirely inside your existing simulation environment (the campus digital twin you are already building). No new infrastructure. No new data sources. No new participants. Each proof reuses assets from your core thesis work and adds 2–3 days of effort.

THESIS STRUCTURE UPGRADE
Your Chapter 7 (Discussion & Future Work) now becomes:
7.1 — Discussion of Core Results
7.2 — Limitations
7.3 — Preliminary Feasibility: Scalability to Urban Networks (Istanbul PoC)
7.4 — Preliminary Feasibility: Serendipity-Based Social Routing
7.5 — Preliminary Feasibility: Multi-Agent Vehicle Negotiation
7.6 — Preliminary Feasibility: Institutional & Commercial Integration Pathways
7.7 — Conclusion

Each 7.x subsection: ~3–4 pages with one table, one figure, and a clear feasibility verdict.
This transforms Chapter 7 from throwaway speculation into one of the most interesting parts of the thesis.

Feasibility Proof Overview
Deferred Capability Lab-Scale Proof Added Effort When Thesis Section
Istanbul city-scale Synthetic Istanbul subgraph (50 nodes) + transfer learning test 3 days Month 3 (with sim experiments) Section 7.3
Serendipity Engine Simulated social matching on existing synthetic agents 2 days Month 3 (with sim experiments) Section 7.4
M2M Agent Bidding 10-vehicle auction simulation in isolated environment 3 days Month 3 (with sim experiments) Section 7.5
Institutional Integration API specification + mockup dashboard with real simulation data 2 days Month 4 (with pilot) Section 7.6
Commercial Product User intent survey + revenue model analysis from pilot feedback 2 days Month 4 (with pilot) Section 7.6

Total additional effort: ~12 days, distributed across Months 3–4 when you already have the simulation running and the pilot active. This is tight but doable because every proof reuses existing infrastructure.

Proof 1: Istanbul City-Scale Transferability
ORIGINAL CLAIM
Once the campus pilot succeeds, the psychometric routing methodology can scale to optimizing commutes from any point in Istanbul to the university.

Why You Cannot Build This Fully
Istanbul has ~20,000 road segments, complex ferry/metro/metrobus intermodal connections, and severe topological constraints (Bosphorus, hills). Full implementation requires city-scale traffic data, regulatory partnerships, and months of engineering. None of this fits in a thesis timeline.
What You CAN Prove in 3 Days
The question to answer: Does the persona-weighted cost function that works on campus produce meaningfully different routes on an urban road network? If yes, the methodology transfers. If the weights collapse (everyone gets the same route regardless of persona), city-scale is fundamentally harder than campus-scale.
Lab Experiment Design
Parameter Specification
Network Extract a 50-node subgraph of Istanbul from OSM covering one realistic commute corridor (e.g., Kadıköy → Maslak via E-5 and coastal road alternatives). Include: highway, secondary road, ferry, metro, and walking edges.
Annotations Manually annotate 15–20 edges with: scenic_score (Bosphorus views vs. highway), elevation, is_covered (metro vs. walking), reliability_score (metro schedule vs. traffic variance).
Agents Reuse the same 5 persona clusters from your campus simulation. Deploy 500 synthetic agents with the same psychometric distributions.
Test Run persona-weighted routing on the Istanbul subgraph using the EXACT same cost function and weight coefficients calibrated from campus. Measure route diversity (how many distinct routes are produced across personas) and alignment scores.
Comparison Compare campus route diversity vs. Istanbul route diversity. If Istanbul produces equal or greater route diversity, transferability is supported.

Expected Outcome and Thesis Claim
Likely result: Istanbul will produce HIGHER route diversity than campus because urban networks have more alternative paths with greater attribute variance (a scenic Bosphorus ferry vs. a fast underground metro vs. a flexible scooter along the coast). This is actually a stronger result than campus—it suggests the method improves with network complexity.

THESIS FIGURE: 7.3.1
Side-by-side map comparison: 3 persona-differentiated routes on campus (left) vs. 3 persona-differentiated routes on the Istanbul corridor (right). Visual proof that route divergence increases with network scale.

THESIS FIGURE: 7.3.2
Bar chart: Route diversity index (number of unique routes / number of personas) for campus vs. Istanbul subgraph. Higher is better for scalability argument.

The Transfer Learning Angle (Bonus)
If you have time, run one additional test: take the weight coefficients you calibrated from your campus field study (the real human data) and apply them unchanged to Istanbul. Measure whether the persona-alignment scores remain comparable. If they do, you can write:
“The psychometric weight parameters calibrated from campus field data produced comparable persona-alignment scores (campus: M = 0.74, SD = 0.12; Istanbul: M = 0.71, SD = 0.15; t(998) = 1.42, p = 0.16) on the urban subnetwork without recalibration, suggesting the model generalizes across network topologies.”
That single sentence, backed by data, is worth more than 10 pages of speculative future work.

Proof 2: Serendipity Engine (Social Routing)
ORIGINAL CLAIM
The system can match users with high-value social connections by routing compatible individuals onto shared paths or transport modes. Travel time becomes a networking asset.

Why You Cannot Build This Fully
Real social matching requires user liquidity (hundreds of concurrent users with known intents), a recommendation engine, privacy-compliant profile sharing, and a consumer-grade app. Your pilot has 80–120 participants over two weeks—far too sparse for real-time social matching.
What You CAN Prove in 2 Days
The question to answer: In a simulated campus with realistic demand patterns, how often do persona-compatible users naturally share overlapping routes and time windows? If the overlap rate is significant (say, >15% of trips), the Serendipity Engine has a viable liquidity floor.
Lab Experiment Design

1. Define compatibility: Two agents are “socially compatible” if their Big Five cosine similarity > 0.7 AND they share an academic department or interest tag (simulated from class schedules).
2. Run your existing campus simulation (2,000 agents, persona-aware routing, full Tuesday schedule).
3. Post-hoc analysis: For each trip, check if any compatible agent was within a 3-minute time window and shared at least 60% route overlap.
4. Measure: Serendipity potential = percentage of trips where a compatible match existed naturally.
5. Then test the “nudge”: For trips where compatible agents are within a 5-minute window but NOT overlapping, calculate the cost of shifting one agent’s departure by 1–3 minutes. What percentage of “near-miss” matches can be converted with minimal time disruption?

KEY METRIC: SERENDIPITY YIELD
Serendipity Yield = (Natural matches + Nudge-converted matches) / Total trips

If this exceeds 15%, the Serendipity Engine is viable at campus scale.
If it exceeds 5%, it is viable at city scale (where user density is 10–100x higher).

Expected result: campus yield ~8–18% (campus populations are socially clustered by department, so compatible people already walk similar routes at similar times).

Additional Angle: The “Weak Ties” Analysis
Granovetter’s “Strength of Weak Ties” (1973) argues that the most valuable social connections are not between similar people, but between people in different social clusters bridged by shared contexts. Run a second analysis:
• Cross-department matches: How often do agents from different departments share routes? These are the high-value serendipitous encounters.
• Compare: Intra-department match rate vs. cross-department match rate. If persona-aware routing increases cross-department overlap (because open/extraverted personas from different departments converge on scenic routes), you have a genuinely novel finding.

THESIS FIGURES: 7.4.x
Figure 7.4.1: Heatmap showing serendipity potential by time-of-day and campus zone.
Figure 7.4.2: Network graph of cross-department match potential (nodes = departments, edge weight = match frequency).
Table 7.4.1: Serendipity yield breakdown: natural vs. nudge-converted, intra- vs. cross-department.

Proof 3: Multi-Agent Micro-Economy (Vehicle Bidding)
ORIGINAL CLAIM
Instead of centralized fleet dispatch, individual vehicles (scooters, shuttles) have autonomous AI agents that bid competitively to serve users, creating a decentralized micro-economy for mobility.

Why You Cannot Build This Fully
A real M2M bidding system requires a message broker (MQTT/NATS), vehicle hardware integration, real-time bid resolution under latency constraints, anti-collusion mechanisms, and regulatory compliance. This is a PhD-level distributed systems project on its own.
What You CAN Prove in 3 Days
The question to answer: Does decentralized vehicle agent bidding produce better (or at least comparable) fleet utilization compared to centralized dispatch? And does incorporating the user’s psychometric profile into the bid evaluation improve user-vehicle matching?
Lab Experiment Design
Build an isolated simulation with:
• 10 vehicle agents (5 scooters, 3 bikes, 2 shuttles), each with a simple bidding strategy.
• 50 user agents with psychometric profiles, requesting trips over a 2-hour simulated window.
• 3 dispatch strategies to compare:

Strategy Logic What It Represents
A: Centralized Nearest available vehicle assigned to user. No persona awareness. Current industry standard (Uber/Lyft model)
B: Blind Bidding Each vehicle agent bids based on: proximity + battery/fuel level + predicted demand at destination. Lowest-cost bid wins. Decentralized M2M without psychometrics
C: Psychometric Bidding Same as B, but bid evaluation includes persona match score: an anxious user penalizes scooter bids in rain; an open user rewards novel vehicle types. Full M2M with behavioral awareness

Vehicle Agent Bid Function
BID EQUATION
Bid(v, u) = α·Proximity(v, u) + β·Energy(v) + γ·NextDemand(v.destination) + δ·PersonaMatch(v.type, u.profile)

Where:
Proximity(v, u) = 1 - (distance(v, u) / max_distance), normalized [0,1]
Energy(v) = battery_level or fuel_level, normalized [0,1]
NextDemand(v.destination) = predicted demand at vehicle’s post-trip location [0,1]
PersonaMatch(v.type, u.profile) = compatibility score based on:
• Scooter: rewards Openness, penalized by high Neuroticism
• Shuttle: rewards Extraversion (social transport), Conscientiousness (reliable schedule)
• Bike: rewards Openness + low Neuroticism (physical effort, exposure)

Strategy A: α=1, β=0, γ=0, δ=0 (nearest vehicle wins)
Strategy B: α=0.4, β=0.2, γ=0.4, δ=0 (smart bidding, no persona)
Strategy C: α=0.3, β=0.15, γ=0.3, δ=0.25 (full psychometric bidding)

Metrics to Measure
Metric Measures Expected Winner
Average wait time How quickly users get a vehicle B or C (bidding distributes fleet better)
Fleet utilization rate % of time vehicles are actively serving trips vs. idle B or C (demand prediction reduces idle)
Persona alignment score How well the assigned vehicle matches user’s profile C (by design, but by how much?)
Bid convergence time How many bid rounds needed to resolve dispatch A (instant, but lower quality)
Fairness (Gini coefficient) Are some vehicles overworked while others idle? B or C (bidding self-balances workload)

The publishable insight: If Strategy C achieves comparable wait times to A and B while significantly improving persona alignment, you have proven that decentralized psychometric dispatch is feasible without sacrificing operational efficiency. This is a strong claim that directly supports a future M2M paper.

THESIS FIGURES: 7.5.x
Figure 7.5.1: Radar chart comparing all 3 strategies across 5 metrics.
Figure 7.5.2: Bid resolution timeline for a sample trip (showing vehicle agents competing).
Table 7.5.1: Pairwise statistical comparison (A vs B, B vs C, A vs C) for each metric.

Proof 4: Institutional Integration Pathway
ORIGINAL CLAIM
The system could be integrated into university administration systems to guide students to classes and manage campus mobility for events and guests.

Why You Cannot Build This Fully
Real institutional integration requires: API access to the university’s SIS (Student Information System), IT security review, data sharing agreements, bureaucratic approval cycles (3–12 months), and likely KVKK/GDPR compliance for student data processing. None of this fits a thesis timeline.
What You CAN Prove in 2 Days
The question to answer: Can the system’s outputs be formatted into actionable institutional dashboards and APIs that a university administration could consume? You don’t need permission to build a mockup—you need permission to deploy.
Lab Deliverables 6. API Specification (OpenAPI/Swagger): Design a formal REST API that exposes your simulation’s capabilities as institutional endpoints:

Endpoint Method Purpose
POST /api/v1/route/suggest POST Input: origin, destination, persona_id. Output: top-3 persona-ranked routes with ETAs, modality, and carbon.
GET /api/v1/campus/congestion GET Real-time congestion heatmap based on predicted demand from class schedules.
POST /api/v1/event/mobility-plan POST Input: event details (location, expected attendance, time). Output: recommended shuttle scheduling, parking allocation, suggested pedestrian flow routes.
GET /api/v1/fleet/status GET Current vehicle positions, utilization, predicted idle vehicles, rebalancing recommendations.
GET /api/v1/analytics/persona-distribution GET Aggregate (anonymized) persona cluster statistics for campus planning.

7. Mockup Dashboard: Build a single-page Streamlit dashboard that a campus administrator would see. Feed it REAL data from your simulation runs:
   ◦ Live campus congestion heatmap (from simulation output)
   ◦ Shuttle utilization chart (from fleet experiment)
   ◦ Event mobility planner: admin selects an event, system shows predicted congestion and recommended mitigations
   ◦ Persona distribution overview (anonymized aggregate)

8. Integration cost estimate: A brief technical analysis (1 page) estimating what a real integration would require: expected development time, required university APIs, data protection measures, and maintenance costs.

WHY THIS MATTERS FOR THE THESIS
The dashboard and API spec transform your research from “academic exercise” to “deployment-ready prototype.” Committee members can see exactly how this would work in practice. It also makes the thesis much stronger for industry partnerships post-graduation.

Proof 5: Commercial Product Viability
ORIGINAL CLAIM
The optimization could pivot toward a standalone consumer app: personalized routing, parking finder, commute companion matching.

Why You Cannot Build This Fully
A consumer app requires: native mobile development, real-time GPS, payment infrastructure (if premium), App Store approval, marketing, customer support, and ongoing maintenance. This is a post-thesis startup, not a thesis deliverable.
What You CAN Prove in 2 Days
The question to answer: Is there measurable user demand for psychometric mobility features? And what would they pay for it? You already have 80–120 pilot participants—harvest their opinions systematically.
Added to Pilot Post-Study Survey
Append 8 questions to your existing post-study SUS survey (adds ~2 minutes):

# Question Scale

Q1 I would use a mobile app that suggests routes based on my personality/mood. 7-point Likert (Strongly Disagree → Strongly Agree)
Q2 I would use a feature that matches me with like-minded commuters on shared transport. 7-point Likert
Q3 I would use a smart parking finder that considers my personality (e.g., less stressful parking for anxious drivers). 7-point Likert
Q4 Which feature would you value most? Rank: persona routing, social matching, smart parking, event navigation
Q5 I would pay for a premium version of this service. 7-point Likert
Q6 What monthly price would you consider fair for a premium mobility assistant? Multiple choice: Free only / ₺10 / ₺25 / ₺50 / ₺100+
Q7 What is your biggest daily transportation frustration on campus? Open text
Q8 Would you recommend this type of app to a friend? 0–10 NPS (Net Promoter Score)

Analysis Output
• Demand validation: If Q1 mean > 5.0 on 7-point scale, there is strong user intent for the core product.
• Feature prioritization: Q4 ranking determines MVP feature set for a commercial product.
• Willingness to pay: Q5 + Q6 produce a price sensitivity curve. Even if most say “free only” (expected), any willingness to pay signals commercial viability.
• NPS: An NPS > 30 is “good” for a prototype; > 50 is “excellent.” This is a standard VC/investor metric.
• Cross-persona analysis: Do certain persona clusters show higher willingness to pay or higher feature interest? (e.g., do “high-openness” users value the Serendipity Engine more?). This is a publishable interaction effect.

THESIS FIGURES: 7.6.x
Figure 7.6.1: Feature demand distribution (stacked bar chart, Likert responses for Q1–Q3).
Figure 7.6.2: Feature ranking heatmap (Q4, broken down by persona cluster).
Figure 7.6.3: Price sensitivity curve (Q6) with persona cluster overlay.
Table 7.6.1: NPS by persona cluster with statistical comparison.

Integration into Main Timeline
These feasibility proofs slot into your existing schedule without disrupting core thesis work:
When Core Thesis Work Feasibility Proof (Added) Why It Fits Here
Month 3, Week 1 Running Experiment 1 (persona vs. utilitarian) Istanbul subgraph test (Proof 1) Simulation is already running; just add a second graph
Month 3, Week 2 Running Experiment 2 (fleet rebalancing) Serendipity analysis (Proof 2) Post-hoc analysis on existing simulation output
Month 3, Week 3 Running Experiment 3 (behavioral load balancing) M2M bidding simulation (Proof 3) Isolated experiment; reuses agent/vehicle framework
Month 4, Week 1 Setting up field pilot Build institutional dashboard mockup (Proof 4) Dashboard uses simulation data already generated
Month 4, Week 3 Pilot running, collecting data Add commercial survey questions (Proof 5) Appended to existing post-study survey

Defense Strategy: How to Present These Proofs
During your thesis defense, these feasibility proofs serve a specific tactical purpose: they preempt the committee’s most common criticism of scope-limited work.

ANTICIPATED COMMITTEE QUESTION #1
"This only works on a campus. How do you know it would work in a real city?"

Your response: "Excellent question. In Section 7.3, I present a preliminary scalability test. I extracted a 50-node subgraph of Istanbul’s Kadıköy–Maslak corridor and ran the identical cost function with campus-calibrated weights. Route diversity actually increased with network complexity [show Figure 7.3.2], and alignment scores remained comparable without recalibration [show Table 7.3.1]. This suggests the methodology transfers, though full urban validation is future work."

ANTICIPATED COMMITTEE QUESTION #2
"You mention social matching and decentralized vehicle dispatch. These are interesting ideas but you haven’t demonstrated them."

Your response: "I conducted two preliminary feasibility studies within the simulation environment. The Serendipity analysis [Section 7.4] shows that X% of campus trips have natural social matching potential, which rises to Y% with minor departure nudges. The M2M bidding experiment [Section 7.5] demonstrates that decentralized psychometric dispatch matches centralized dispatch on wait time while improving persona alignment by Z%. Both justify dedicated follow-up research."

ANTICIPATED COMMITTEE QUESTION #3
"Is anyone actually going to use this? Is there real demand?"

Your response: "In the post-pilot survey [Section 7.6], N participants rated persona-aware routing at [mean] on a 7-point intent scale. The NPS was [score], which is [good/excellent] for a prototype. Feature ranking analysis revealed that [top feature] was most valued, particularly among [specific persona cluster]. X% expressed willingness to pay, with a median price point of ₺[amount]/month."

Summary: The Full Thesis Architecture (Updated)
With feasibility proofs included, your thesis now covers:

Chapter Content Status Evidence Type
1 Introduction & Motivation Month 5 Narrative
2 Literature Review Continuous Survey
3 System Architecture: Digital Twin + Agent Framework Month 1 Technical
4 Psychometric Framework: Cost Function + LLM Orchestration Month 2 Mathematical
5 Simulation Experiments & Results (3 core experiments) Month 3 Quantitative
6 Field Study: Real-User Pilot & Results Month 4 Empirical
7.1–7.2 Discussion & Limitations Month 5 Analysis
7.3 Feasibility: Istanbul Scalability Month 3 Preliminary
7.4 Feasibility: Serendipity Engine Month 3 Preliminary
7.5 Feasibility: M2M Vehicle Bidding Month 3 Preliminary
7.6 Feasibility: Institutional & Commercial Pathways Month 4 Mixed Methods
7.7 Conclusion Month 6 Synthesis

Your thesis now has 3 core experiments + 5 feasibility proofs + 1 field study. This is a thesis that proves a novel contribution rigorously AND demonstrates it has legs beyond the campus. That is the difference between a thesis that gets defended and a thesis that gets cited.

End of Document
