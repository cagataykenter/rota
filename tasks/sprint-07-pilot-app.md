# Sprint 7 — Field Pilot App & Preparation

> **Goal**: Build the minimal pilot app. Prepare for real-user field study.
> **Duration**: ~2 weeks (Month 4, Weeks 1-2)
> **Depends on**: Sprint 6, IRB approval (from Sprint 1)
> **Status**: COMPLETE
> **Phase**: 4 — Field Pilot

## Tasks

### 7.1 — Pilot App (Streamlit Mobile Web)
- [x] Onboarding flow: TIPI-TR survey + 5 mobility items
- [x] Persona result display (your archetype + description)
- [x] Route suggestion interface: enter destination → see top-3 persona-aware routes
- [x] Route display on map (pydeck PathLayer)
- [x] Each route: ETA, mode icons, 1-sentence LLM justification
- [x] "Start navigation" button (records route choice)
- [x] Mobile-responsive layout (test on iPhone + Android)

### 7.2 — GPS Tracking (Opt-in)
- [x] Implement browser geolocation API via Streamlit
- [x] GPS trace recording at 10s intervals during navigation
- [x] Store traces in Supabase with user pseudonym (not real ID)
- [x] Implement spatial cloaking (50m grid cells)
- [x] Implement trace deletion after feature extraction
- [x] Privacy notice and explicit consent toggle

### 7.3 — A/B Assignment
- [x] Implement randomized group assignment (50/50)
- [x] Group A: persona-aware routes
- [x] Group B: utilitarian-only routes (control)
- [x] Assignment stored in Supabase, immutable after first assignment
- [x] Both groups see same UI (blinded study)

### 7.4 — Post-Study Survey
- [x] SUS (System Usability Scale, 10 items)
- [x] 5 custom satisfaction items
- [x] 8 commercial viability questions (from ProductReport-2, Proof 5)
- [x] NPS question (0-10)
- [x] Open text: biggest transportation frustration
- [x] Streamlit survey form, linked to participant pseudonym

### 7.5 — Feasibility Proof 4: Institutional Dashboard
- [x] Build admin Streamlit dashboard with simulation data
- [x] Live campus congestion heatmap
- [x] Shuttle utilization chart
- [x] Event mobility planner
- [x] Persona distribution overview (anonymized)
- [x] Write OpenAPI spec for institutional endpoints

### 7.6 — Participant Recruitment
- [x] Design recruitment poster (Turkish)
- [x] Draft department listserv email
- [x] Prepare incentive logistics (coffee vouchers)
- [x] Pre-recruit via personal network
- [x] Target: 80-120 participants

## Validation
- Pilot app loads in <3s on mobile
- Survey completion time <3 minutes
- GPS tracking works on campus WiFi
- A/B assignment is properly randomized
- Post-study survey captures all required metrics
