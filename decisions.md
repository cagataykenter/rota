# decisions.md — Architecture Decision Records

---

## ADR-001: Mesa 3.x + NetworkX as Primary Simulation Framework

**Status**: Accepted
**Date**: 2026-03-03

**Context**: Need an agent-based simulation framework for campus-scale mobility modeling (500 nodes, 2,000-5,000 agents). Must be Python-native, support network-based movement, and integrate with the scientific computing ecosystem.

**Decision**: Use Mesa 3.x with NetworkX for all simulation work. SUMO is available as optional coupling layer for vehicle traffic physics only.

**Alternatives Considered**:
- SUMO (primary): Excellent for traffic physics but models roads/lanes, not open campus spaces. XML config overhead. Would be primary for city-scale but overkill for campus.
- MATSim: City/regional scale (100K+ agents). Python bindings immature ("very early stages"). Java dependency. 600-page learning curve. **Rejected.**
- AnyLogic: Best pedestrian visualization but Java-based, no Python API, licensing limitations. **Rejected.**
- NetLogo: GIS extension unreliable with Python. Logo language limits complex agent behaviors. **Rejected.**

**Consequences**:
- (+) Pure Python, seamless integration with data science stack
- (+) NetworkX natively represents campus graph (buildings as nodes, paths as edges)
- (+) Mesa's AgentSet API allows clean persona-parameterized behavior
- (-) Pure Python = slower than C++ (SUMO). Acceptable at campus scale.
- (-) No built-in traffic physics. Must implement simplified movement model.

---

## ADR-002: TIPI Turkish as Primary Psychometric Instrument

**Status**: Accepted
**Date**: 2026-03-03

**Context**: Need a short-form Big Five instrument validated in Turkish. Must be completable in under 3 minutes to maintain pilot participation rates. BFI-10 (recommended in initial planning) has no validated Turkish adaptation.

**Decision**: Use TIPI Turkish (Atak, 2013) as primary screening instrument (10 items). BFI-2-XS (Cemalcilar et al., 2021, 15 items) as backup if higher reliability is needed. Supplement with 5 custom mobility items.

**Alternatives Considered**:
- BFI-10 (Rammstedt & John, 2007): No formal Turkish validation exists. **Rejected.**
- BFI-44 Turkish: Strong validity (α > 0.75) but 44 items = participant dropout. **Rejected for screening, available for validation study.**
- BFI-2-XS Turkish: 15 items, validated on nationally representative sample. Strong option but 50% longer than TIPI. **Backup.**
- NEO-PI-R: 240 items. Gold standard but impractical. **Rejected.**

**Consequences**:
- (+) TIPI-TR has highest reported reliability of any TIPI adaptation worldwide (α = .81-.86)
- (+) 10 items + 5 mobility = 15 questions, under 3 minutes
- (+) Well-cited source (Atak, 2013, Archives of Neuropsychiatry)
- (-) Lower reliability than full BFI-2 (trade-off for brevity)
- (-) May need BFI-2-XS fallback if TIPI-TR differentiation is insufficient

---

## ADR-003: Supabase + FastAPI as Backend Stack

**Status**: Accepted
**Date**: 2026-03-03

**Context**: Need a backend that handles: user auth, personality profiles, campus graph storage, route computation results, simulation data, and survey responses. Must support PostGIS for spatial queries. Solo developer, thesis timeline.

**Decision**: Supabase (hosted PostgreSQL + Auth + PostGIS) for storage. FastAPI for API layer.

**Alternatives Considered**:
- SQLite + file-based: Simpler but no spatial queries, no auth, no real-time subscriptions. **Rejected for pilot phase.**
- Firebase: NoSQL, poor for relational data (personality profiles → routes → experiments). No PostGIS. **Rejected.**
- Self-hosted PostgreSQL: Full control but operational overhead. Supabase provides this with zero ops. **Rejected for thesis timeline.**

**Consequences**:
- (+) PostGIS for spatial queries (campus locations, route geometries)
- (+) Supabase Auth for pilot user management
- (+) Free tier sufficient for thesis scale
- (+) Auto-generated REST API reduces boilerplate
- (-) Vendor dependency (acceptable for thesis; data is exportable)

---

## ADR-004: Python-Only for Thesis Build

**Status**: Accepted
**Date**: 2026-03-03

**Context**: Initial product vision included TypeScript/Next.js frontend. Thesis timeline (6 months) requires focus on scientific computing and publishable results.

**Decision**: Entire thesis build is Python-only. User-facing interfaces use Streamlit. No TypeScript, no React, no Next.js until post-graduation product pivot.

**Consequences**:
- (+) Single language, single ecosystem, single toolchain
- (+) Direct access to scipy, sklearn, mesa, networkx without bridging
- (+) Streamlit provides adequate UI for pilot study
- (-) Not a production-grade consumer app (acceptable — thesis, not product)

---

## ADR-005: Streamlit + pydeck for Visualization

**Status**: Accepted
**Date**: 2026-03-03

**Context**: Need to visualize campus graph, routes, simulation state, and pilot dashboards. Options: Mesa's SolaraViz, Streamlit + pydeck, Dash + Plotly, custom HTML.

**Decision**: Streamlit + pydeck (deck.gl wrapper) for all visualization. st.pydeck_chart() for map layers, Plotly for metrics charts.

**Alternatives Considered**:
- Mesa SolaraViz: Built-in but limited customization, tied to simulation state. **Used for debugging only.**
- Dash + Plotly: More powerful than Streamlit but heavier setup, callback-based architecture adds complexity. **Rejected for solo developer.**
- Custom HTML/JS: Maximum flexibility but thesis-timeline-incompatible. **Rejected.**

**Consequences**:
- (+) Fastest path to interactive campus map visualization
- (+) pydeck ScatterplotLayer for buildings, PathLayer for routes
- (+) Plotly charts embedded via st.plotly_chart()
- (-) Streamlit's top-to-bottom rerun model limits interactivity

---

## ADR-006: KVKK Compliance Architecture

**Status**: Accepted
**Date**: 2026-03-03

**Context**: Turkish data protection law (KVKK) is stricter than GDPR for academic research. No viable research exemption. GPS data classified as sensitive (2025 amendment). Psychometric data should be treated as special category.

**Decision**: Implement 5-layer anonymization: (1) pseudonymization, (2) spatial cloaking 50-100m, (3) k-anonymity k≥5, (4) differential privacy ε≤1, (5) GPS trace deletion after feature extraction. Explicit consent required for all data types. Data stored on Turkish-hosted infrastructure (Supabase region: Frankfurt is closest, but investigate Turkish hosting).

**Consequences**:
- (+) Full KVKK compliance
- (+) Ethics board approval facilitated by thorough data protection plan
- (-) Spatial cloaking reduces GPS precision for route deviation analysis
- (-) Additional implementation effort for anonymization pipeline
