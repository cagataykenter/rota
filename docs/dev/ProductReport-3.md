# Psychometric-aware campus mobility: a comprehensive research foundation

A campus-scale system that routes students based on validated personality profiles — integrating Big Five, Dark Triad, cognitive biases, and moral foundations into multi-modal micro-mobility optimization — sits at a genuinely novel intersection of transportation psychology, agent-based simulation, and LLM-driven behavioral modeling. **No existing system, startup, or research group combines validated psychometric instruments with multi-modal campus routing.** The closest work — HappyRouting (Bethge et al., 2024), which predicts transient driver emotions from road context — and a 2025 PLOS ONE study confirming that Sensation Seeking subdimensions predict pedestrian route preferences both stop short of using stable psychometric profiles as routing inputs. The technical infrastructure to build this system is mature: Mesa 3.x + NetworkX for simulation, Istanbul's IBB open data portal for transit feeds, Supabase for storage, and an emerging wave of LLM-agent transport frameworks (GATSim, LLMTraveler, OpenCity) from 2024–2025 that directly support persona-conditioned mobility agents. Turkish psychometric instruments are well-validated, with the TIPI Turkish (Atak, 2013) showing the strongest short-form reliability of any TIPI adaptation worldwide, and the BFI-2 Turkish (Cemalcilar et al., 2021) offering a state-of-the-art full instrument validated on nationally representative samples.

---

## 1. The state of psychometric routing research reveals a clear gap between theory and implementation

The theoretical foundation for personality-driven routing rests on four seminal papers. Prato (2009) in the *Journal of Choice Modelling* established the comprehensive framework for route choice modeling through discrete choice analysis, but focused on rational utility maximization without psychometric variables. Anable (2005) in *Transport Policy* demonstrated that attitudinal segmentation — grouping travelers into psychographic clusters like "Complacent Car Addicts" and "Aspiring Environmentalists" — predicts mode choice **far better than socio-demographics**, with the same behavior arising from different psychological motivations. Ory & Mokhtarian (2005) documented the intrinsic utility of travel itself, showing that personality and lifestyle shape how much people want to travel beyond instrumental needs. Chorus et al. (2006) contributed random regret minimization models as alternatives to expected utility in travel choice, relevant to how personality moderates information processing in navigation systems.

Recent empirical work (2020–2026) confirms personality–transport links but with modest effect sizes. Eriksson et al. (2022) found in a Gothenburg sample (N=1,068) that **car driving associates with low Openness and high Conscientiousness**, public transport with high Agreeableness, and cycling with Environmental Personality — though all effects were "quite modest." Wang et al. (2020) demonstrated that Big Five traits can be inferred from CAN-bus driving signals (accelerator, steering, speed) in a BMW i3 study, opening the door to implicit personality measurement. For autonomous vehicle acceptance, Openness and Extraversion show positive effects while Neuroticism is negative.

The critical gap is implementation. Agent-based transport models like MATSim and SUMO represent individual differences through statistical distributions and sociodemographic attributes, not psychometric profiles. The emerging LLM-agent paradigm — discussed in detail in Section 5 — is the first framework capable of bridging this gap by enabling personality-conditioned agent behavior at scale.

---

## 2. Beyond the Big Five: seven psychometric instruments have demonstrated transport relevance

The thesis's 24-parameter persona schema draws on constructs that each have independent empirical support in mobility research.

**Dark Triad** research in driving behavior is well-established. Burtăverde et al. (2018) found **psychopathy is the strongest Dark Triad predictor of aggressive driving**, with physical aggression and "progress impeded" driving anger explaining 50.8% of variance. Ghavam et al. (2023) extended this to the Dark Tetrad (adding sadism), finding sadism and aggression predict serious traffic offenses among convicted offenders. Instruments include the Dirty Dozen (12 items), Short Dark Tetrad/SD4 (Moshagen et al., 2020), and SRP-III for psychopathy.

**Sensation Seeking** (Zuckerman, 1994) is the most extensively validated personality construct in transport research. Across 40 studies reviewed by Jonah (1997), 36 found positive relationships with risky driving, accounting for **10–15% of variance** — a substantial effect for a single trait. The four subscales (Thrill & Adventure Seeking, Disinhibition, Boredom Susceptibility, Experience Seeking) show differential associations with speeding, drunk driving, and mobile phone use while driving.

**Traffic Locus of Control** (T-LOC), developed by Özkan & Lajunen (2005), measures four dimensions: Self, Other Drivers, Vehicle/Environment, and Fate. Internal LOC predicts lower driving anger and safer behavior, while Fate LOC predicts more traffic offenses. Critically, T-LOC has been **validated in Turkish** and is malleable through training interventions.

**Cognitive biases** in transport represent a rapidly growing research area. Mindell & Watkins (2024, *Journal of Transport & Health*) identified that loss aversion (valuing current mode ~2× more than alternatives), status quo bias (maintaining travel habits to save cognitive load), anchoring (negative first impressions of new modes persisting), and ambiguity bias (preferring known risks of driving over unknown public transport risks) collectively explain "car stickiness." Adam (2024) measured these biases in 650+ French respondents, finding systematic differences of up to **1.75 standard deviations** between users and non-users of the same transport mode. Prospect Theory applications to route choice (Connors & Sumalee, 2009) capture loss aversion and probability weighting, going beyond the expected utility maximization in Prato's (2009) framework.

**Moral Foundations Theory** has not been directly applied in transport research — a clear gap — though moral and fairness considerations are extensively studied in transport policy acceptance. Eriksson et al. (2006) found moral considerations and perceived fairness crucial for fuel tax acceptability. Eliasson (2016) distinguished "consumer perspective" from "citizen perspective" in congestion pricing, with equity and environmental justice concerns operating through moral channels that Haidt's framework could formalize.

Additional validated instruments include the **Driving Anger Scale** (Deffenbacher et al., 1994), where high-anger drivers are 3.5–4× more likely to drive aggressively, and the **Barratt Impulsivity Scale**, which correlates with all maladaptive driving styles but is conceptually distinct from sensation seeking.

---

## 3. Turkish Big Five instruments are well-validated, but the BFI-10 specifically is not

**No formal, widely cited Turkish validation of the BFI-10 (Rammstedt & John, 2007) exists.** The thesis should use one of several well-validated alternatives:

The **TIPI Turkish** (Atak, 2013; *Archives of Neuropsychiatry*, N=420) is the standout short-form option. It demonstrated Cronbach's alphas of **.81–.86** across all five dimensions and test-retest reliabilities of **.87–.89** — making it, according to a 2023 *Frontiers in Psychology* scoping review (Thørrisen et al.), the **only TIPI adaptation worldwide with acceptable internal consistency on all five dimensions** and the highest average test-retest reliability among 17 tested versions. CFA fit indices are excellent (GFI=.95, CFI=.93, RMSEA=.03).

The **BFI-2 Turkish** (Cemalcilar, Baruh, Kezer, Soto, Sümer & John, 2021; *Personality and Individual Differences*) is the state-of-the-art comprehensive instrument. Published in a top-tier journal with big-name authors including Nebi Sümer (Sabancı University) and Oliver John (Berkeley), it was validated on both a student convenience sample and a nationally representative community sample of Turkish young adults aged 18–35. It also validated abbreviated versions: **BFI-2-S (30 items) and BFI-2-XS (15 items)**, the latter being a practical alternative to the BFI-10.

Additional validated instruments include the BFI-44 Turkish (Karaman, Doğan & Çoban, 2010; N=1,153 university students; α=.75–.86), the NEO-PI-R Turkish (Gülgöz, 2002, confirming five-factor congruence), and the indigenously developed SDKT/Adjective-Based Personality Test (Bacanlı, İlhan & Aslan, 2009; 40 bipolar adjective pairs designed specifically for Turkish culture). The five-factor structure has been replicated across all Turkish adaptations, though community samples show lower reliability than student samples.

Key Turkish personality researchers include **Nebi Sümer** (Sabancı University), **Zeynep Cemalcilar** (Koç University), **Sami Gülgöz** (Koç University), **Oya Somer** (Ege University), and **Hasan Bacanlı** (Gazi University).

---

## 4. Mesa 3.x with NetworkX is the optimal simulation framework for a campus thesis

A systematic comparison of five simulation platforms — SUMO, MATSim, Mesa, NetLogo, and AnyLogic — against campus-scale requirements (multi-modal, <500 nodes, Python-centric, solo developer) yields clear recommendations.

**Mesa 3.x** (latest v3.5.0, published in JOSS as "Mesa 3: Agent-based modeling with Python in 2025") is the top choice for a thesis project. Its `Network` space uses NetworkX natively, making campus graph representation natural — buildings as nodes, pathways as weighted edges. The major 3.x rewrite introduced event scheduling (now stable), a new SolaraViz browser-based visualization system, and `model.agents.do()`/`shuffle_do()` replacing the old scheduler. It requires Python 3.12+ and offers full agent-behavior flexibility through pure Python classes, Jupyter integration, and seamless connection to the data science stack. For 500–5,000 agents on a <500-node campus network, performance is well within acceptable bounds despite being pure Python.

**SUMO** is an excellent secondary option or coupling layer for traffic physics. Its TraCI Python API is mature, it natively supports pedestrians (via JuPedSim integration), bicycles, and public transport, and its C++ core makes a campus-scale simulation trivial computationally. The limitation is that SUMO models roads and lanes, not open spaces — campus quads and plazas require workarounds. The XML-based configuration adds learning overhead. The recommended architecture: **Mesa manages high-level agent decisions (personality-driven mode choice, routing preferences) while SUMO executes physical simulation** if realistic traffic dynamics are needed.

**MATSim is not recommended** for campus-scale work. It is designed for city/regional scale (100K+ agents) with an iterative co-evolutionary approach that adds no value at campus scale. Python bindings are immature — `matsim-python-tools` self-describes as "very early stages" and cannot run simulations. The Java dependency and steep learning curve (the MATSim book is ~600 pages) make it impractical for a solo thesis developer.

**NetLogo** has a GIS extension and is good for quick prototyping, but its Logo language limits complex agent behaviors, and known issues with GIS extension loading through pyNetLogo make Python integration unreliable. **AnyLogic** offers best-in-class pedestrian visualization but is Java-based with no native Python API, and the free Personal Learning Edition has size and time limitations.

The recommended full tech stack for a solo thesis developer:

- **Simulation**: Mesa 3.x + NetworkX (campus graph from OSM; agents with personality-parameterized decision logic)
- **Storage**: Supabase (hosted PostgreSQL with auto-generated REST APIs, realtime WebSocket subscriptions, free tier sufficient for thesis; PostGIS extension available for spatial queries)
- **API**: FastAPI (native async for long-running simulations, WebSocket support for real-time state streaming, auto-generated Swagger/ReDoc documentation, Pydantic validation)
- **Visualization**: Streamlit + pydeck (Python wrapper for deck.gl; `st.pydeck_chart()` for ScatterplotLayer/PathLayer campus maps; Plotly charts for metrics; fastest path to interactive visualization)

An estimated **8-week development timeline** is feasible: weeks 1–2 for campus graph and basic agents, weeks 3–4 for personality-parameterized behaviors and routing, week 5 for Supabase schema and FastAPI endpoints, week 6 for Streamlit dashboard, and weeks 7–8 for calibration and experiments.

---

## 5. LLM-agent transport simulation exploded in 2024–2025 and directly supports persona-conditioned mobility

The field underwent a paradigm shift. Nearly every major transport-LLM paper was published in late 2024 or 2025, building on Park et al.'s (2023) generative agents architecture from UIST '23. The memory-reflection-planning cognitive backbone — where agents store observations in a memory stream, periodically reflect on salient patterns, and generate hierarchical plans that are dynamically revised — has become the standard for urban mobility agents.

**GATSim** (2025, *Transportation Research Part C*) is the most directly relevant framework. It integrates LLM-based agents with urban mobility simulation, featuring a mobility foundation model for population synthesis, hierarchical memory systems, and personality-informed planning. Agents generate realistic macroscopic traffic patterns without explicit behavior coding — the behavior emerges from persona conditioning and memory.

**LLMTraveler** (Wang et al., 2024/2025, *Transportation Research Part C*) demonstrates LLM agents making day-to-day route choices using memory systems that learn from past experiences while balancing personality traits. Results align with laboratory data and compare favorably to multinomial logit and reinforcement learning models. Open-source LLMs like LLaMA proved effective, providing cost-effective alternatives to GPT-4.

A critical finding for the thesis comes from **Liu et al. (2025, arXiv:2505.19003)**: persona-based conditioning using only socio-demographic role-playing is **insufficient** for realistic travel behavior — learned personas that capture behavioral preferences significantly improve alignment. Their dual-agent framework uses a calibration agent to optimize personas via "textual pseudo-gradient descent," validated on real-world route choice data. However, a cautionary note from the Alan Turing Institute (2025) warns that LLM persona agents are "at best, shallow simulators of humans," with recovered personality structures differing from human baselines.

Scalability strategies are maturing. **OpenCity** (2024) demonstrated a "group-and-distill" approach achieving **600× efficiency gains** by clustering similar agents, reducing LLM API calls dramatically. **MobileCity** (2025) uses asynchronous batched inference and constrained multiple-choice action selection to simulate 4,000 agents efficiently. For a campus simulation with 500–5,000 agents, locally deployed fine-tuned models (7B–8B parameters) can match GPT-4o performance on transport tasks while eliminating API costs — a practical path for thesis-scale work.

---

## 6. Istanbul offers rich open data but campus-specific gaps represent a thesis contribution

The **IBB Open Data Portal** (data.ibb.gov.tr) provides IETT bus GTFS data (routes, schedules, stops) and a comprehensive multi-modal GTFS dataset covering minibuses, ferries (Şehir Hatları, İDO), Marmaray, and metro. A Transportation Demand Forecast Model with 2020 and 2040 network data is also available. All data is accessible via a CKAN-based API without authentication.

**OpenStreetMap coverage** for Istanbul university campuses is partial. Campus perimeters and main buildings are generally mapped for ITU Maslak, Boğaziçi, Sabancı, and Koç, but **internal pedestrian paths, cycling infrastructure, and building functions are under-mapped** — a gap the thesis can address through field survey. Basaraner (2020) at Yıldız Technical University found OSM building positional accuracy compatible with 1:5000 scale (average deviation <3m), but completeness varies by area. The Geofabrik Turkey extract (~595MB, updated daily) provides the base data.

**Elevation data** is critical for Istanbul campus routing — Boğaziçi University sits on a steep hill above Bebek described by students as "life-threatening" for walking. SRTM GL1 (30m resolution, free via OpenTopography) and Copernicus DEM (30m) provide adequate elevation data for routing. Integration involves draping the path network over the DEM and calculating grade percentages per segment.

**No GTFS data exists for university shuttles** — each university operates shuttles independently. Collecting and standardizing campus shuttle GTFS would be a valuable data contribution. A published study on Turkish suburban campus transport (2018, *Case Studies on Transport Policy*, N=1,345) and the ITU Campus Lab cycling project (WRI/EMBARQ Turkey, 2013) provide some baseline data, but **no published campus mobility digital twin exists for any Istanbul university**.

Istanbul has a **Disaster-Focused Digital Twin Platform** (frd.ibb.istanbul) and a **3D city model** (3bistanbul.ibb.gov.tr) with mesh models from oblique aerial imagery on Cesium, produced by BİMTAŞ. The Istanbul Smart City Strategic Plan (2021–2030) outlines ~180 projects across governance, transport, energy, and environment themes. However, none address campus-scale personality-aware mobility.

Weather data is available from OpenWeatherMap (free tier: 1,000 calls/day; Istanbul city ID: 745044) or the Turkish Meteorological Service (MGM), though the latter has limited public API access. Istanbul's **~130 rainy days per year** and strong Bosphorus winds significantly affect micro-mobility decisions.

---

## 7. KVKK compliance requires explicit consent with no viable research exemption

Turkey's Personal Data Protection Law (KVKK, Law No. 6698) is structurally modeled on EU Directive 95/46/EC but is **stricter than GDPR for academic research**. The critical analysis for this thesis:

**Psychometric data** is not explicitly listed as special category data under Article 6(1), but personality instruments measuring traits adjacent to philosophical beliefs or mental health states may be reclassified — the practical recommendation is to treat all psychometric data as special category. **GPS/location data** was explicitly added to sensitive data categories in 2025 KVKK amendments, and research shows that **4 spatio-temporal points can uniquely identify 95% of individuals** (de Montjoye et al., 2013, *Scientific Reports*), making location data inherently high-risk.

Unlike GDPR Article 89, which provides a broad, structured research exemption with presumed compatibility for further processing, **KVKK Article 28(2)(c)** offers only a narrow scientific research exemption conditional on not violating privacy rights. This means **explicit consent is non-negotiable** for both personality questionnaires and GPS tracking — separate, specific, informed, freely given, and revocable consent for each data type.

University ethics board (Etik Kurul) approval is mandatory, required by TR DİZİN (Turkey's national journal index) since 2020 for all research involving human participant data collection. The application must include KVKK compliance documentation, informed consent forms, data management plans, and risk assessments. Allow **2–3 months** for approval, with potential for additional review cycles given the GPS tracking component.

A five-layer anonymization architecture is recommended: (1) pseudonymization with key stored separately, (2) spatial cloaking to 50–100m grid cells and temporal aggregation to 15–30 minute windows, (3) k-anonymity (k≥5) with l-diversity for personality scores, (4) differential privacy (ε≤1) for published statistics, and (5) GPS-specific techniques including geo-indistinguishability and deletion of raw traces after feature extraction. **Data should be stored on Turkish-hosted servers** to avoid cross-border transfer complications under Article 9.

---

## 8. The competitive landscape confirms a first-mover opportunity in personality-aware campus mobility

The most proximate existing work spans four categories, none of which fully addresses what this thesis proposes:

**Emotion/affect routing** includes HappyRouting (Bethge et al., 2024), which predicts driver emotions from road context using ML and modified A* search (happy routes increase perceived valence by 11% but take 1.25× longer), and AffectRoute (Quercia et al., 2014), which crowdsources "beautiful/quiet/happy" route scores. Both infer transient states rather than using stable personality traits. A 2025 PLOS ONE study validated that Big Five and Sensation Seeking subdimensions predict pedestrian route preferences — confirming the thesis premise — but stopped at observation rather than system implementation.

**Context-aware routing** is a growing field. Routify (ACM RecSys 2024) uses air quality, noise, and green space with IoT data and user-adjustable weights, achieving 33% green index improvement. HeiGIT's OpenRouteService offers green, quiet, and heat-stress routing. None incorporate user psychology.

**Campus mobility platforms** exist but lack personality features. Flexigo, a Turkish-origin platform, offers integrated shuttle, carpool, and bike services for universities. The Texas A&M campus digital twin (2025) demonstrates mobility-aware course timetabling across walking, cycling, e-scooters, and shuttles — the closest campus-scale precedent — but uses no psychometric profiling.

**MaaS in Turkey is at "beginner level"** according to Turkish academic sources. Trafi operates in Istanbul, Ankara, Bursa, and Izmir for basic public transport routing. Istanbul participates in the EIT Urban Mobility Program. No Turkish research group currently works on personality-aware routing — this thesis would be pioneering in the Turkish context.

Key research groups working on adjacent problems include MIT's JTL-Transit Lab (Prof. Jinhua Zhao; behavioral foundations of urban mobility), TU Delft's Smart Public Transport Lab (Prof. Oded Cats; personalized passenger information, social routing), HeiGIT at Heidelberg (Prof. Alexander Zipf; healthy/green/quiet routing via OpenRouteService), and the HappyRouting team (David Bethge; affective computing + automotive HCI). Mattersight (now NICE Nexidia) commercially validated "Predictive Behavioral Routing" matching customers to call center agents via personality profiles — proving the concept's commercial viability, though only in customer service rather than physical mobility.

---

## Conclusion: five strategic advantages position this thesis at an unclaimed intersection

First, the 24-parameter persona schema (OCEAN + Dark Triad + Moral Foundations + cognitive biases + linguistic markers + conflict dynamics) is **more comprehensive than any existing transport-personality model** — most studies use Big Five alone, missing the 10–15% variance explained by Sensation Seeking, the aggressive driving prediction power of Dark Triad psychopathy, and the transport policy acceptance mechanisms captured by moral foundations.

Second, the Turkish instrumentation ecosystem is mature enough for immediate deployment. The **TIPI Turkish for rapid screening** combined with **BFI-2-XS (15 items) for comprehensive profiling** provides a dual-instrument strategy with strong psychometric backing, avoiding the need to validate the BFI-10 from scratch.

Third, the **Mesa 3.x + NetworkX + Supabase + FastAPI + Streamlit** stack is entirely open-source, Python-native, and feasible for a solo developer on a thesis timeline — with SUMO available as an optional coupling layer for traffic physics and the GATSim/LLMTraveler architectures providing templates for LLM-agent integration.

Fourth, Istanbul's data infrastructure — GTFS feeds from IBB, 30m elevation DEMs, a 3D city model, and smart city APIs — provides the geographic foundation, while the **gap in campus-internal path data and shuttle GTFS** creates opportunities for primary data contributions.

Fifth, the LLM-agent transport field is at peak momentum with the core frameworks (GATSim, LLMTraveler, OpenCity) published in 2024–2025. The thesis can ride this wave while contributing the novel element of validated psychometric conditioning — moving beyond the "shallow simulation" of demographic-only personas that current work identifies as insufficient. The KVKK compliance requirements, while more restrictive than GDPR for research, are navigable with proper consent architecture, Turkish data hosting, and the multi-layer anonymization strategy outlined above.