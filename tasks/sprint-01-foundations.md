# Sprint 1 — Foundations & Campus Graph

> **Goal**: Build the campus digital twin as a weighted directed graph. Produce first thesis figure.
> **Duration**: ~2 weeks (Month 1, Weeks 1-2)
> **Depends on**: Project setup
> **Status**: Planned
> **Phase**: 1 — Campus Digital Twin

## Tasks

### 1.1 — Submit IRB/Ethics Application
- [ ] Draft ethics application (A/B routing study, GPS tracking, psychometric survey)
- [ ] Prepare informed consent forms (Turkish, KVKK-compliant)
- [ ] Prepare data management plan (5-layer anonymization)
- [ ] Submit to university Etik Kurul
- [ ] Track application status

### 1.2 — Campus OSM Data Extraction
- [ ] Identify target campus and bounding box coordinates
- [ ] Download pedestrian network via OSMnx
- [ ] Download cycling network via OSMnx
- [ ] Download driving network via OSMnx
- [ ] Extract building footprints as nodes
- [ ] Save raw data to `data/osm/`

### 1.3 — Campus Graph Construction
- [ ] Convert OSM data to weighted directed NetworkX graph
- [ ] Define node schema: ID, name, type, lat/lng, capacity
- [ ] Define edge schema: source, target, distance_m, walk_time_s, surface_type
- [ ] Add elevation data from SRTM/Copernicus DEM
- [ ] Compute edge grades (slope percentage)
- [ ] Save graph to `data/campus/campus_graph.json`

### 1.4 — Manual Edge Annotation
- [ ] Identify 15-20 key campus edges for annotation
- [ ] Annotate: scenic_score (1-5)
- [ ] Annotate: is_covered (bool)
- [ ] Annotate: surface_type (paved/gravel/stairs)
- [ ] Annotate: measured walk time (GPS logger)
- [ ] Store annotations in `data/campus/edge_annotations.json`

### 1.5 — Multi-Modal Layer
- [ ] Add shuttle route edges (from timetable)
- [ ] Add scooter-allowed zone edges
- [ ] Add car-accessible road edges
- [ ] Add modality-specific travel times per edge
- [ ] Add mode transfer nodes (walk ↔ shuttle, walk ↔ scooter)
- [ ] Define availability_schedule for time-dependent edges

### 1.6 — Implement Core Cost Function
- [ ] Implement persona weight derivation from OCEAN vector
- [ ] Implement weight normalization (Σwᵢ = 1)
- [ ] Implement route attribute extraction (T, D, S, E, R, K)
- [ ] Implement C(r, p) computation
- [ ] Unit tests with 5 hardcoded personas
- [ ] Property-based tests (Hypothesis): weights always sum to 1, cost always ≥ 0
- [ ] Test: different personas produce different costs for same route

### 1.7 — A* Pathfinding with Persona Weights
- [ ] Implement persona-weighted A* on campus graph
- [ ] Implement top-K path computation (K=5)
- [ ] Test with 5 hardcoded personas on 3 real O-D pairs
- [ ] Verify: routes diverge meaningfully across personas
- [ ] If routes identical → graph lacks edge diversity → add more attributes

### 1.8 — First Thesis Figure
- [ ] Generate Figure 3.1: Campus graph visualization (nodes colored by type, edges by modality)
- [ ] Generate Figure 3.2: 3 routes for 3 distinct personas between same O-D pair
- [ ] Save to `analysis/figures/`
- [ ] Export publication-quality versions to `thesis/figures/`

## Validation
- Campus graph has ≥50 nodes, ≥100 edges
- Cost function has ≥20 unit tests + 5 property-based tests
- 3 distinct personas produce visually different routes on same O-D
- Figures are publication-quality (300 DPI, labeled axes)
