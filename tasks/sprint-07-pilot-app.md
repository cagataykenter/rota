# Sprint 7 — Field Pilot App & Preparation

> **Goal**: Build the minimal pilot app. Prepare for real-user field study.
> **Duration**: ~2 weeks (Month 4, Weeks 1-2)
> **Depends on**: Sprint 6, IRB approval (from Sprint 1)
> **Status**: Planned
> **Phase**: 4 — Field Pilot

## Tasks

### 7.1 — Pilot App (Streamlit Mobile Web)
- [ ] Onboarding flow: TIPI-TR survey + 5 mobility items
- [ ] Persona result display (your archetype + description)
- [ ] Route suggestion interface: enter destination → see top-3 persona-aware routes
- [ ] Route display on map (pydeck PathLayer)
- [ ] Each route: ETA, mode icons, 1-sentence LLM justification
- [ ] "Start navigation" button (records route choice)
- [ ] Mobile-responsive layout (test on iPhone + Android)

### 7.2 — GPS Tracking (Opt-in)
- [ ] Implement browser geolocation API via Streamlit
- [ ] GPS trace recording at 10s intervals during navigation
- [ ] Store traces in Supabase with user pseudonym (not real ID)
- [ ] Implement spatial cloaking (50m grid cells)
- [ ] Implement trace deletion after feature extraction
- [ ] Privacy notice and explicit consent toggle

### 7.3 — A/B Assignment
- [ ] Implement randomized group assignment (50/50)
- [ ] Group A: persona-aware routes
- [ ] Group B: utilitarian-only routes (control)
- [ ] Assignment stored in Supabase, immutable after first assignment
- [ ] Both groups see same UI (blinded study)

### 7.4 — Post-Study Survey
- [ ] SUS (System Usability Scale, 10 items)
- [ ] 5 custom satisfaction items
- [ ] 8 commercial viability questions (from ProductReport-2, Proof 5)
- [ ] NPS question (0-10)
- [ ] Open text: biggest transportation frustration
- [ ] Streamlit survey form, linked to participant pseudonym

### 7.5 — Feasibility Proof 4: Institutional Dashboard
- [ ] Build admin Streamlit dashboard with simulation data
- [ ] Live campus congestion heatmap
- [ ] Shuttle utilization chart
- [ ] Event mobility planner
- [ ] Persona distribution overview (anonymized)
- [ ] Write OpenAPI spec for institutional endpoints

### 7.6 — Participant Recruitment
- [ ] Design recruitment poster (Turkish)
- [ ] Draft department listserv email
- [ ] Prepare incentive logistics (coffee vouchers)
- [ ] Pre-recruit via personal network
- [ ] Target: 80-120 participants

## Validation
- Pilot app loads in <3s on mobile
- Survey completion time <3 minutes
- GPS tracking works on campus WiFi
- A/B assignment is properly randomized
- Post-study survey captures all required metrics
