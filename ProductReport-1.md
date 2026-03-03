
EXECUTION ARCHITECTURE
────────────────────────────────────────
Psychometric Mobility Optimization Platform

Agent-Driven Behavioral Logistics for
Campus Micro-Mobility and Urban Transport

Thesis Execution Roadmap
Timeline: 6 Months  |  Role: Builder + Researcher
February 2026

CONFIDENTIAL — Working Document
 
The Paper-First Principle
CARDINAL RULE
Every line of code you write must produce a figure, table, or result in the thesis.
If it doesn’t contribute to a publishable finding, it gets cut. You are not building a product—you are building a research instrument that happens to produce a product as a side effect.

With a 3–6 month deadline, you cannot afford to build the full system described in the planning document. You need the minimum viable research—the smallest possible implementation that proves a novel, testable hypothesis and generates statistically significant results.
The Novel Contribution
Your thesis proves one core claim: Psychometric-aware routing produces measurably superior outcomes (compliance, satisfaction, efficiency) compared to utilitarian-only routing. This has not been rigorously demonstrated in the literature. The closest work is in “psychological factors in route choice behavior” (Prato, 2009; Chorus et al., 2006), but nobody has built an agentic system that acts on it in real time.
This gives you three publishable claims packed into one thesis:
•	Claim 1 (Behavioral): Psychometric persona classification predicts route preference with statistical significance (χ² test, p < 0.05).
•	Claim 2 (Systems): An LLM-orchestrated multi-modal routing agent can incorporate psychometric context to generate persona-aware route suggestions in real time.
•	Claim 3 (Optimization): Persona-aware fleet distribution reduces aggregate idle time and improves vehicle utilization compared to demand-density-only rebalancing.

THESIS TITLE (WORKING)
"Agent-Based Psychometric Route Optimization: A Multi-Modal Simulation and Field Study on Behavioral Infrastructure for Campus Micro-Mobility"

6-Month Execution Timeline
Working backwards from a thesis deadline at Month 6. Every phase produces thesis content directly.

Period	Phase	Deliverables	Thesis Output
Month 1	Campus Digital Twin	Graph model, synthetic agents, baseline simulation	Chapter 3: Methodology + System Architecture
Month 2	Psychometric Engine	Survey instrument, persona classifier, LLM routing agent	Chapter 4: Psychometric Framework
Month 3	Simulation Experiments	A/B simulation runs, fleet optimization, statistical analysis	Chapter 5: Simulation Results
Month 4	Field Pilot	Real-user beta on campus, deviation tracking, survey	Chapter 6: Field Study Results
Month 5	Analysis & Writing	Statistical validation, comparison tables, discussion	Chapters 1-2, 7: Intro, Lit Review, Discussion
Month 6	Finalization	Thesis draft, revisions, defense prep	Complete thesis + extracted paper

Phase 1: Campus Digital Twin (Month 1)
Week 1–2: Campus Graph Construction
Build the campus as a weighted directed graph. Every building is a node; every path, road, and shuttle route is an edge. This is your foundational data structure—everything else operates on top of it.
Graph Schema
Element	Attributes	Source
Node (Building)	ID, name, type, lat/lng, capacity, event schedule	Campus administration data, OpenStreetMap, manual survey
Edge (Path)	source, target, distance_m, walk_time_s, elevation_delta, surface_type, is_covered, scenic_score	GPS traces (walking survey), Google Maps API for vehicle edges, manual annotation for scenic/covered
Modality Layer	edge_id, mode (walk/bike/scooter/shuttle/car), travel_time_s, cost, carbon_g, availability_schedule	Shuttle timetables (admin), scooter zone maps, campus parking data

PRACTICAL TIP
Don’t over-engineer this. Start with OpenStreetMap data for your campus (export via Overpass API), then manually annotate 15–20 key edges with scenic_score, is_covered, and elevation. You do NOT need centimeter-precision GPS surveys. Academic rigor comes from your experimental design, not cartographic perfection.

Week 3–4: Synthetic Agent Simulation
Before touching real humans, prove the concept works in simulation. This is both scientifically necessary (controlled environment) and thesis-strategic (you can produce results in Month 1).
Agent Architecture
Deploy N = 2,000 synthetic agents into the campus graph (scaled to your campus population). Each agent gets:
•	Origin-Destination pair: Drawn from a realistic class schedule distribution (8:30 AM surge to Faculty of Engineering, etc.).
•	Psychometric profile: A 5-dimensional vector based on a simplified Big Five mapping:
Trait	Mobility Translation	Routing Weight	Range
Neuroticism	Anxiety / time-pressure sensitivity	Higher = prioritize fastest + safest routes	[0.0, 1.0]
Openness	Willingness to try new routes/modes	Higher = accept scenic/novel routes	[0.0, 1.0]
Extraversion	Social routing preference	Higher = prefer shared/social transport	[0.0, 1.0]
Conscientiousness	Punctuality sensitivity	Higher = time reliability over speed	[0.0, 1.0]
Agreeableness	Willingness to accept suboptimal routes	Higher = accept nudges/incentives	[0.0, 1.0]

The Psychometric Cost Function
This is the mathematical core of your thesis. Standard routing minimizes a single objective (time). Your system minimizes a persona-weighted multi-objective cost:

CORE EQUATION: Persona-Weighted Route Cost
C(r, p) = w₁(p)·T(r) + w₂(p)·D(r) + w₃(p)·(1 - S(r)) + w₄(p)·E(r) + w₅(p)·(1 - R(r)) + w₆(p)·K(r)

Where for route r and persona p:
  T(r) = normalized travel time [0,1]
  D(r) = normalized distance [0,1]
  S(r) = scenic score [0,1] (inverted: low scenic = high cost for open personas)
  E(r) = normalized elevation gain [0,1]
  R(r) = reliability score [0,1] (inverted: low reliability = high cost for conscientious)
  K(r) = normalized carbon emission [0,1]

Weight vector w(p) is derived from psychometric profile p = (N, O, E, C, A):
  w₁ = 0.3 + 0.4·N       (neurotic → time-obsessed)
  w₂ = 0.1 + 0.2·(1-O)  (closed → prefers short/familiar)
  w₃ = 0.05 + 0.35·O    (open → values scenic)
  w₄ = 0.1 + 0.2·N       (neurotic → avoids exertion)
  w₅ = 0.1 + 0.4·C       (conscientious → values reliability)
  w₆ = 0.05 + 0.25·A    (agreeable → eco-conscious)

Weights are normalized: Σwᵢ = 1 for each persona.

This equation is your primary intellectual contribution. The specific coefficients (0.3, 0.4, etc.) are initial estimates—your field study in Phase 3 will empirically calibrate them. The thesis narrative: “We proposed this model, validated it in simulation, then calibrated it with real-world data.”
Simulation Tool Selection
Tool	Use Case	Why	Thesis Fit
SUMO	Vehicle traffic simulation	Industry standard, publishable, handles multi-modal	Required for Claim 3 (fleet optimization)
Python + NetworkX	Pedestrian/micro-mobility routing	Fast prototyping, custom cost functions, easy A/B testing	Required for Claim 1 + 2 (persona routing)
LLM (GPT-4o)	Contextual routing orchestration	Handles weather, clothing, events—non-quantifiable context	Required for Claim 2 (agentic system)
AnyLogic	SKIP for thesis scope	Overkill for campus scale; adds licensing complexity	Optional for future city-scale work

RECOMMENDED STACK FOR THESIS
Python 3.11+ with: NetworkX (graph + routing), SUMO + TraCI (vehicle simulation), OpenAI API (LLM orchestration), Streamlit or Gradio (pilot app UI), pandas + scipy + matplotlib (analysis + figures).

Do NOT use TypeScript/Next.js for the thesis build. You need Python for the scientific computing ecosystem and SUMO’s TraCI API. The consumer product pivot comes after graduation.

Phase 2: Psychometric Engine (Month 2)
The Survey Instrument
You need a psychometric measurement tool that is both scientifically validated and practical (students will not complete a 240-item NEO-PI-R). The field has solved this:
Instrument	Items	Validity	Recommendation
NEO-PI-R	240	Gold standard, highest reliability	No — too long, participants drop off
BFI-44	44	Strong (α > 0.75 all scales)	Good backup option
BFI-10	10	Adequate (α = 0.60–0.80, Rammstedt & John 2007)	YES — Use this + mobility supplement
TIPI (Gosling 2003)	10	Acceptable, widely cited	Alternative to BFI-10

Recommended survey: BFI-10 (10 items) + 5 custom mobility items = 15 questions total. Completion time under 3 minutes. This is critical—your pilot participation rate will live or die on survey length.

The 5 mobility-specific supplement questions should measure:
•	Route familiarity preference (“I prefer routes I already know” — 7-point Likert)
•	Time vs. experience trade-off (“I would take a 5-minute longer route if it is more pleasant”)
•	Social transport openness (“I enjoy sharing rides with people I don’t know”)
•	Environmental priority (“I actively choose lower-carbon transport options”)
•	Modal flexibility (“I’m willing to switch between walking, scooter, and shuttle in one trip”)

These 5 items give you the mobility-specific signal that pure Big Five cannot provide, and they let you validate whether the Big Five mapping (from the cost function) actually correlates with self-reported mobility preferences—which itself is a publishable finding.
The LLM Routing Agent
The agent does NOT replace the cost function. It enhances it with contextual awareness that algorithms cannot quantify. Here is the precise division of labor:
Component	Does	Does Not
A* / Dijkstra on Graph	Computes top-K shortest paths using persona-weighted cost function	Cannot handle qualitative context (weather, events, clothing, mood)
LLM Orchestrator	Re-ranks the top-K paths using real-time context. Explains route choice in natural language.	Does NOT compute routes from scratch. Never calls a pathfinding algorithm—only re-ranks.

This architecture is publishable because it clearly delineates the deterministic (graph algorithm) and probabilistic (LLM) components, which is exactly what reviewers want to see. The LLM is not a black box—it is a context-aware re-ranking layer on top of explainable, reproducible pathfinding.

LLM PROMPT ARCHITECTURE (Simplified)
System: You are a campus mobility agent. Given a user’s psychometric profile and top-K candidate routes, re-rank routes based on current context. Output: ranked list with 1-sentence justifications.

Context injection: {weather: “rainy”, time: “08:15”, user_persona: {N: 0.8, O: 0.3, ...}, event_at_destination: “exam”, top_k_routes: [{route_1...}, {route_2...}, {route_3...}]}

The LLM receives pre-computed routes and decides: “It’s raining and the user is anxious and heading to an exam—prioritize the covered walkway route even though it’s 2 minutes slower.”

Phase 3: Simulation Experiments (Month 3)
This is where you generate the core results of your thesis. You run controlled A/B experiments in the simulated campus:
Experiment 1: Persona Routing vs. Utilitarian Routing
Parameter	Design
Independent Variable	Routing algorithm: (A) utilitarian shortest-path, (B) persona-weighted cost
Dependent Variables	Route compliance rate, average travel time, route satisfaction (simulated via persona alignment score), system throughput
Agents	N = 2,000 synthetic agents, 5 persona clusters (K-means on Big Five vectors)
Simulation Runs	30 runs per condition (sufficient for statistical power at α = 0.05)
Time Window	08:00–18:00 simulated campus day
Statistical Test	Two-sample t-test for continuous DV; χ² for compliance (categorical)

Hypothesis: Persona-weighted routing increases the alignment score (a measure of how well the assigned route matches the agent’s preference profile) by at least 25% compared to utilitarian routing, without increasing average travel time by more than 15%.
Experiment 2: Persona-Aware Fleet Rebalancing
Using SUMO, simulate a fleet of 30 shared scooters and 5 shuttle vehicles across the campus. Compare two rebalancing strategies:
•	Baseline (Demand-Density): Park idle vehicles near buildings with highest historical demand.
•	Persona-Predictive: Park idle vehicles near buildings where the next predicted demand surge matches the vehicle type (e.g., scooters near buildings where “open/adventurous” students exit class at 10:30).

Key Metric: Average wait time from trip request to vehicle availability. The hypothesis is that persona-predictive rebalancing reduces this by at least 20%.
Experiment 3: Behavioral Load Balancing
The most novel experiment. Simulate a congestion event (e.g., all agents heading to a single building for a university-wide event):
•	Baseline: All agents routed via standard shortest path (creates bottleneck).
•	Behavioral LB: High-agreeableness agents receive micro-incentives (simulated coffee credits) to take alternative routes. High-neuroticism agents are given priority on the fast route.

Key Metric: Peak congestion ratio (agents/meter on bottleneck edge) and total network throughput. This experiment directly supports Pivot 2 from the planning document (“Psychometric Traffic Shaping”) and is the strongest candidate for a standalone academic paper.

THESIS FIGURE OUTPUT (Month 3)
Figure 5.1: Persona cluster distribution (radar chart, 5 clusters on Big Five axes)
Figure 5.2: Route compliance by persona type (grouped bar chart, utilitarian vs. persona-aware)
Figure 5.3: Travel time distribution by condition (box plot, A vs. B)
Figure 5.4: Fleet idle time heatmap (campus map, baseline vs. persona-predictive)
Figure 5.5: Congestion peak comparison (time-series, baseline vs. behavioral LB)
Table 5.1: Statistical significance summary (t-stats, p-values, effect sizes for all experiments)

Phase 4: Field Pilot (Month 4)
The simulation results give you the thesis floor—enough to graduate on. The field pilot gives you the ceiling—real-world validation that makes it publishable in a top venue.
Pilot Design
Parameter	Specification
Participants	N = 80–120 university students (recruit via department listserv + poster)
Duration	2 weeks of tracked campus navigation
App	Minimal Streamlit/Gradio mobile web app (NOT a native app—no time)
Onboarding	BFI-10 + 5 mobility items (15 questions, under 3 minutes)
Daily Use	Participants open app, enter destination, receive persona-aware route suggestion
Tracking	GPS trace (opted-in) to measure route deviation from suggestion
Control Group	50% receive persona-aware routes, 50% receive utilitarian-only routes (randomized)
Post-Study	SUS (System Usability Scale) + 5 custom satisfaction items
Ethics	University IRB/Ethics Board approval REQUIRED. Apply in Month 1.

CRITICAL: APPLY FOR ETHICS APPROVAL IN WEEK 1
IRB/Ethics board reviews take 2–8 weeks. If you wait until Month 4 to apply, you will not have approval in time for the pilot. Submit your ethics application during the first week of Phase 1. You need it to cover: psychometric data collection, GPS tracking, and the A/B intervention design.

Deviation Metric
The key measurement from the field pilot is route deviation—did participants actually follow the suggested route? This is calculated as:

DEVIATION SCORE
D = 1 - (|GPS trace ∩ Suggested route buffer| / |GPS trace|)

Where the buffer is a 30m corridor around the suggested path. D = 0 means perfect compliance; D = 1 means complete deviation.

Your hypothesis: D(persona-aware) < D(utilitarian) with statistical significance.
In plain terms: people follow routes that match their personality more faithfully than generic fastest routes.

Phase 5–6: Analysis, Writing, and Defense (Months 5–6)
Thesis Structure
Chapter	Title	Pages (est.)	Status After Phase
1	Introduction and Motivation	8–10	Written in Month 5
2	Literature Review: Psychometrics in Transport, Agent-Based Mobility, Multi-Modal Routing	15–20	Drafted continuously, finalized Month 5
3	System Architecture: Campus Digital Twin, Graph Model, and Agent Framework	15–20	Complete after Phase 1
4	Psychometric Routing Framework: Cost Function, Persona Classification, LLM Orchestration	15–20	Complete after Phase 2
5	Simulation Experiments and Results	20–25	Complete after Phase 3
6	Field Study: Design, Execution, and Results	15–20	Complete after Phase 4
7	Discussion, Limitations, and Future Work	10–15	Month 5–6

Paper Extraction Strategy
Your thesis contains at least two extractable conference/journal papers:
•	Paper A (Simulation): “Persona-Weighted Multi-Modal Routing: An Agent-Based Simulation Study.” Target: ACM SIGSPATIAL, IEEE ITSC, or TRB (Transportation Research Board). Uses Chapters 3–5.
•	Paper B (Field Study): “Does Personality Predict Path? A Field Experiment on Psychometric Route Compliance in Campus Micro-Mobility.” Target: CHI (Human-Computer Interaction), or Transportation Research Part F (Traffic Psychology). Uses Chapters 4 + 6.

Paper B is the stronger publication candidate because field studies with real human participants are rarer and more valued than pure simulation papers. If you can only extract one paper, prioritize Paper B.

Risk Matrix and Mitigations
Risk	Likelihood	Impact	Mitigation
IRB/Ethics approval delayed	HIGH	CRITICAL	Apply Week 1. Thesis is still passable on simulation-only results (Chapters 3–5) without field study.
Low pilot participation (< 40 users)	MEDIUM	HIGH	Offer incentives (coffee vouchers). Partner with a specific class/professor who requires participation. Pre-recruit in Month 2.
BFI-10 provides insufficient persona differentiation	MEDIUM	MEDIUM	Fall back to BFI-44 (longer but higher reliability). Alternatively, use K-means clustering—even weak signal produces distinct clusters publishably.
Simulation shows no significant difference	LOW	CRITICAL	A null result is still publishable (“we found that persona-aware routing does not significantly improve X”). But unlikely—even random persona assignment should show distributional differences.
SUMO integration too complex	MEDIUM	LOW	Fall back to pure Python discrete-event simulation. SUMO is nice-to-have for vehicle experiments; pedestrian routing works fine in NetworkX alone.
Scope creep into Istanbul pilot	HIGH	HIGH	Istanbul is Chapter 7: Future Work. Do NOT attempt city-scale before thesis defense. It is post-graduation product/research scope.

What to Cut (Scope Discipline)
The planning document contains several ideas that are intellectually exciting but will kill your thesis timeline. Here is what gets deferred:
Feature from Plan	Verdict	Reason
Istanbul city-scale expansion	CUT	Requires city-scale data, regulatory partnerships, massive compute. Future Work chapter.
Serendipity Engine (social matching)	CUT	Requires user liquidity you won’t have in pilot. Mention in Discussion as future direction.
Multi-Agent Micro-Economies (M2M bidding)	CUT	Fascinating but adds a second thesis worth of complexity. Future Work.
Institutional integration (admin systems)	CUT	Requires bureaucratic approval cycles incompatible with thesis timeline.
Commercial app development	CUT	Post-thesis. Your pilot “app” is a Streamlit prototype, not a product.
Carbon tracking / eco-scoring	KEEP (LITE)	Include as one weight in the cost function (K(r)). No separate carbon dashboard.
Zero-idle fleet optimization	REFRAME	Reframe as “persona-predictive rebalancing” (Experiment 2). Drop “zero-idle” framing.
Behavioral Load Balancing	KEEP	This is your strongest novel experiment (Experiment 3). Keep and execute.

Month 1: Week-by-Week Breakdown
Your first 30 days determine whether you stay on track or fall behind. Here is the granular plan:
Week 1: Foundations
•	Day 1–2: Submit IRB/Ethics application (use your university’s template; describe A/B routing study with GPS tracking and psychometric survey).
•	Day 2–3: Export campus OSM data via Overpass API. Clean into NetworkX graph (nodes = buildings, edges = walkable paths).
•	Day 4–5: Walk the campus with a phone GPS logger. Annotate 20 key edges with: scenic_score (1–5), is_covered (bool), surface_type, and measured walk time.
•	Day 6–7: Add vehicle edges: shuttle routes (from timetable), scooter-allowed zones, car-accessible roads. Add modality-specific travel times.
Week 2: Multi-Modal Graph + Baseline
•	Day 8–10: Implement A* pathfinding with the persona-weighted cost function in Python. Test with 5 hardcoded persona profiles.
•	Day 11–12: Verify: for each persona, does the system produce meaningfully different routes? (The “anxious” persona should prefer the fastest covered path; the “open” persona should prefer the scenic uncovered path.) If routes are identical for most personas, your graph lacks edge diversity—add more attributes.
•	Day 13–14: Generate Figure 3.1 (campus graph visualization) and Figure 3.2 (example routes for 3 distinct personas on the same O-D pair). These go directly into Chapter 3.
Week 3–4: Synthetic Agent Simulation
•	Day 15–18: Generate 2,000 synthetic agents with Big Five profiles (sample from multivariate normal, means/SDs from published Turkish BFI norms if available, otherwise use international norms).
•	Day 19–21: Implement demand model: agents have class schedules that determine O-D pairs and departure times. Use a realistic campus schedule template.
•	Day 22–25: Run baseline simulation (utilitarian routing for all 2,000 agents). Measure: average travel time, path overlap (congestion), modal split.
•	Day 26–28: Run persona-aware simulation (same agents, persona-weighted routing). Measure same metrics + persona-alignment score.
•	Day 29–30: Preliminary statistical comparison. Generate draft figures for Chapter 5. Write Chapter 3 first draft (system architecture).

Academic Positioning and Literature
Your literature review must position this work at the intersection of three fields. Here are the foundational references to anchor your thesis:
Transport Psychology and Route Choice
•	Prato, C.G. (2009). “Route choice modeling: past, present and future research directions.” Journal of Choice Modelling, 2(1), 65–90.
•	Chorus, C.G., Molin, E.J., & Van Wee, B. (2006). “Use and effects of Advanced Traveller Information Services.” Transport Reviews, 26(6), 671–690.
•	Prato, C.G. & Bekhor, S. (2006). “Applying branch and bound technique to route choice set generation.” Transportation Research Record, 1985, 19–28.
•	Bovy, P.H. & Stern, E. (1990). Route Choice: Wayfinding in Transport Networks. Kluwer Academic.
Agent-Based Modeling in Urban Mobility
•	Bazzan, A.L.C. & Klügl, F. (2014). “A review on agent-based technology for traffic and transportation.” The Knowledge Engineering Review, 29(3), 375–403.
•	Horni, A., Nagel, K., & Axhausen, K.W. (eds.) (2016). The Multi-Agent Transport Simulation MATSim. Ubiquity Press.
•	Lopez, P.A. et al. (2018). “Microscopic Traffic Simulation using SUMO.” IEEE ITSC 2018.
Personality and Mobility Behavior
•	Ory, D.T. & Mokhtarian, P.L. (2005). “When is getting there half the fun? Modeling the liking for travel.” Transportation Research Part A, 39(2–3), 97–123.
•	Anable, J. (2005). “‘Complacent Car Addicts’ or ‘Aspiring Environmentalists’?” Transport Policy, 12(1), 65–78.
•	Rammstedt, B. & John, O.P. (2007). “Measuring personality in one minute or less.” Journal of Research in Personality, 41(1), 203–212. [BFI-10 validation]
LLM Agents in Decision Systems
•	Park, J.S. et al. (2023). “Generative Agents: Interactive Simulacra of Human Behavior.” UIST 2023.
•	Xi, Z. et al. (2023). “The Rise and Potential of Large Language Model Based Agents.” arXiv:2309.07864.
•	Wang, L. et al. (2023). “A Survey on Large Language Model based Autonomous Agents.” arXiv:2308.11432.

Next Steps: Your First 72 Hours
1.	Submit IRB/Ethics application. Do this before anything else. If your university has a fast-track for minimal-risk studies, use it.
2.	Set up the Python project. Create a repo with: /src (routing engine), /simulation (agent framework), /data (campus graph), /analysis (statistics + figures), /thesis (LaTeX or Word chapters).
3.	Download campus OSM data. Run: overpass-api.de query for your campus bounding box. Import into NetworkX.
4.	Implement the cost function. The equation from this document, in Python. Test it with 5 hardcoded personas on 3 real O-D pairs from your campus.
5.	Generate your first thesis figure. Plot the campus graph with 3 different colored routes for 3 different personas between the same two buildings. When you can see the routes diverging based on personality, you have a working prototype.

End of Document
