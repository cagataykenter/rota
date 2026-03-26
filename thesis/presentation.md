---
title: "Agent-Based Psychometric Route Optimization — Personality-Driven Campus Mobility & Infrastructure Design"
subtitle: ""
author: "Çağatay Kenter & Bora Akbaş"
date: "Boğaziçi University — Management Information Systems — March 2026"
---

\newpage

# Chapter 1: Introduction

## The Problem

Every navigation app gives every user the same route. But personality predicts how people move — anxious people avoid dark alleys, adventurous people seek scenic detours, conscientious people want the fastest path. We don't compete with Google Maps (they solve shortest-path perfectly). We solve a different problem: **"Given WHO you are, WHICH route will make you happiest?"**

The practical end goal goes beyond individual routing: personality-segmented demand reveals **WHO will use WHAT infrastructure**, enabling campus planners to place bike racks, scooter docks, and shuttle stops where they will actually be used — not where aggregate demand averages suggest.

## Research Questions

- **RQ1:** Can personality traits be mapped to routing weights via MNL, producing better outcomes than one-size-fits-all routing?
- **RQ2:** Can personality-segmented demand inform WHERE to place infrastructure (bike racks, scooter docks, shuttle stops)?

## Why Boğaziçi University?

| Parameter | Value | Source |
|-----------|-------|--------|
| Students | ~17,000 (13K undergrad + 4K graduate) | BU Fact Sheet 2025-26 |
| Staff | ~2,500 | BU website |
| Campus area | 167 hectares (6 campuses) | Wikipedia TR |
| Thesis scope | ~50 ha (South + North + Hisar + Uçaksavar) | OSM bounding box |
| Elevation | 4–135m (steep hillside, 84 stairways) | SRTM 30m DEM |
| Pedestrian network | 740 nodes, 1,892 edges | OSMnx extraction |
| Daily internal trips | ~21,060 (ITE rate estimate) | ITE Trip Gen. Manual |
| Faculties | 4 faculties + 6 institutes + 2 schools | Fact Sheet |

![Campus walking network — 740 nodes across 4 sub-campuses](analysis/figures/campus_graph_overview.png)

## Five Value Pillars

| # | Pillar | Explanation |
|---|--------|-------------|
| 1 | Cities need WHO moves, not just WHERE | Personality data tells planners which infrastructure each group will actually use |
| 2 | Cold-start personalization | 2-minute survey vs. weeks of behavioral tracking |
| 3 | Equity | Standard routing underserves extreme profiles (Reserved d=1.563) |
| 4 | Subjective experience | Satisfaction gains without changing the physical path |
| 5 | Research primitives | Gamma/delta matrices are testable, refineable by others worldwide |

\newpage

# Chapter 2: Literature Review

## Key Research Foundations

| Strand | Key Papers | Gap Addressed |
|--------|-----------|---------------|
| Route choice modeling | McFadden (1974), Prato (2009), Train (2009) | No personality → weights mapping |
| Personality & mobility | Ory & Mokhtarian (2005), Anable (2005) | Correlations shown, but never formalized into routing |
| Pedestrian behavior | Guo & Rao (2008), Borst et al. (2009) | Deviations from shortest path are systematic, not random |
| Agent-based modeling | Mesa (Kazil et al., 2020), GATSim (Liu et al., 2025) | No campus ABM with psychometric profiles |
| LLM agents | LLMTraveler (Wang et al., 2025), OpenCity (Yan et al., 2024) | Persona-conditioned but no formal MNL backbone |
| Scenic/context routing | Quercia et al. (2014), Belen et al. (2023) | Reactive (needs behavioral history), not proactive |

## Four Research Gaps

1. No **personality → routing weight** mapping via MNL
2. No **proactive** personalization (predicts before observing behavior)
3. No campus ABM with **psychometric agent heterogeneity**
4. No framework translating persona demand into **infrastructure design**

\newpage

# Chapter 3: System Architecture

## Core Equation: MNL Cost Function

$$C(r, p) = \sum_k \beta_k(p) \cdot f_k(r) \quad \text{where} \quad \beta_k(p) = \beta_{0k} + \sum_j \gamma_{kj} \cdot \Psi_j$$

- **8 route attributes** (f_k): time, scenic, elevation, reliability, carbon, crowding, weather, lighting
- **6 personality traits** (Psi_j): O, C, E, A, N, SS (from TIPI-TR survey, [0,1] normalized)
- **Gamma matrix (8x6):** PRIMARY THESIS OUTPUT
- Weights floored at 1e-4, L1 normalized to sum = 1
- Alignment = 1 - C(r, p); higher = better persona-route match

## The Gamma Matrix — How Personality Shapes Routing

| Attribute \ Trait | O | C | E | A | N | SS |
|-------------------|------|------|-------|------|------|-------|
| time | 0.00 | 0.10 | 0.00 | 0.00 | **0.35** | 0.00 |
| scenic | **0.30** | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| elevation | 0.00 | 0.00 | 0.00 | 0.00 | 0.20 | **-0.15** |
| reliability | 0.00 | **0.35** | 0.00 | 0.00 | 0.00 | 0.00 |
| carbon | 0.00 | 0.00 | 0.00 | **0.25** | 0.00 | 0.00 |
| crowding | 0.00 | 0.00 | **-0.15** | 0.00 | **0.25** | 0.00 |
| weather | 0.00 | 0.00 | 0.00 | 0.00 | 0.20 | -0.10 |
| lighting | 0.00 | 0.00 | 0.00 | 0.00 | 0.20 | 0.00 |

**Reading the matrix:** gamma(time, N) = 0.35 means high-Neuroticism people strongly prioritize fast routes. gamma(scenic, O) = 0.30 means high-Openness people strongly prefer scenic routes. gamma(elevation, SS) = -0.15 means sensation seekers *tolerate* steep terrain.

## Worked Example: Explorer Persona

Persona: O=0.85, C=0.40, E=0.60, A=0.55, N=0.30, SS=0.80

| Attribute | beta_0 | + gamma . Psi | = Raw Weight | Normalized |
|-----------|--------|-------------|-------------|------------|
| Time | 0.25 | -0.020 | 0.230 | **0.184** |
| Scenic | 0.08 | +0.076 | 0.156 | **0.125** |
| Elevation | 0.10 | -0.034 | 0.066 | 0.053 |
| Crowding | 0.08 | -0.030 | 0.050 | 0.040 |

For a route with attributes f = (T=0.6, S=0.8, E=0.3, R=0.7, K=0.1, W=0.5, X=0.4, L=0.6):
**Cost = 0.236, Alignment = 0.764** — this Explorer gets a scenic, moderately-fast route.

\newpage

## Campus Digital Twin

| Component | Specification | Source |
|-----------|--------------|--------|
| Nodes | 740 (pedestrian intersections) | OSMnx |
| Edges | 1,892 (paths, stairs, roads) | OSMnx |
| Stairways | 84 segments | OSM `highway=steps` |
| Elevation | 4–135m | SRTM 30m DEM (N41E029) |
| Walk time adjustment | Tobler's function: t = L / v × (1 + 3g²) | Tobler (1993) |

**Edge annotation pipeline** (8 attributes from OSM + DEM):

| Attribute | How Computed |
|-----------|-------------|
| scenic_score | Highway type: footway/path = 0.7, residential = 0.4, primary = 0.2 |
| crowding_level | Highway type + width: narrow footway = 0.6, wide road = 0.2 |
| weather_exposure | Covered paths = 0.1, tree-lined = 0.4, exposed = 0.9 |
| safety_lighting | OSM `lit` tag: lit=yes → 0.9, no → 0.1, unknown → 0.5 |
| elevation_gain | abs(grade) from SRTM DEM node elevations |
| travel_time | Edge length / 4.5 km/h × Tobler grade adjustment |
| carbon_emission | 0 for walk; 15 g/km scooter; 200 g/km car |
| reliability | 0.8 default; reduced for construction/closures |

## Agent-Based Simulation (Mesa 3.5)

**Agent lifecycle:**

```
INIT: PersonaProfile → derive_weights() → 8 routing weights
      Assign 3 daily trips from demand model (11 campus zones)

STEP (each simulated minute, 07:00-19:00):
  IF departure_time reached:
    route = A*(graph, origin, dest, persona_weights)
    Record: alignment, time, distance, mode, CO2
```

**Scale:** 2,000 agents × 3 trips = 6,000 routes per day. ~30s per walk-only run.

## Demand Model: 11 Campus Zones

| Zone Type | Count | Examples | Trip Role |
|-----------|-------|---------|-----------|
| Academic | 5 | Engineering, Science, Albert Long | Destination (morning), Origin (evening) |
| Dormitory | 2 | Superdorm, South Dorm | Origin (morning), Destination (evening) |
| Social | 2 | Cafeteria, Cafe | Destination (lunch) |
| Entrance | 2 | South Gate, North Gate | Origin/Destination (commuters) |

**Three daily trips per agent:**

| Trip | Departure | Origin → Destination |
|------|-----------|---------------------|
| Morning | N(08:00, 15min) | Dormitory/Entrance → Academic |
| Lunch | N(12:00, 20min) | Academic → Social |
| Evening | N(17:00, 30min) | Social/Academic → Dormitory/Entrance |

## Five Persona Archetypes

| Archetype | O | C | E | A | N | SS | Route Preference |
|-----------|------|------|------|------|------|------|------------------|
| Efficient Commuter | 0.35 | **0.80** | 0.45 | 0.55 | 0.50 | 0.30 | Fastest, most reliable |
| Explorer | **0.80** | 0.40 | 0.60 | 0.50 | 0.35 | **0.80** | Scenic, adventurous |
| Anxious Walker | 0.40 | 0.55 | 0.30 | 0.55 | **0.80** | 0.20 | Well-lit, flat, quiet |
| Social Navigator | 0.55 | 0.50 | **0.80** | **0.75** | 0.35 | 0.55 | Popular, social routes |
| Eco-Conscious | 0.60 | 0.60 | 0.50 | **0.80** | 0.40 | 0.40 | Green, low-carbon |

## Trait Correlation Matrix for Persona Generation

| | O | C | E | A | N | SS |
|---|------|------|------|------|------|------|
| **O** | 1.00 | 0.05 | 0.20 | 0.10 | -0.15 | **0.30** |
| **C** | 0.05 | 1.00 | 0.10 | 0.25 | -0.25 | -0.10 |
| **E** | 0.20 | 0.10 | 1.00 | 0.15 | **-0.35** | 0.20 |
| **A** | 0.10 | 0.25 | 0.15 | 1.00 | -0.25 | -0.05 |
| **N** | -0.15 | -0.25 | **-0.35** | -0.25 | 1.00 | -0.15 |
| **SS** | **0.30** | -0.10 | 0.20 | -0.05 | -0.15 | 1.00 |

Strongest: N↔E = -0.35 (neurotics are introverted), O↔SS = 0.30 (open = novelty-seeking). Eigenvalue-clipped for PSD sampling.

\newpage

# Chapter 4: Psychometric Framework

## Survey Instruments

| Instrument | Items | Time | Reliability | Use |
|-----------|-------|------|-------------|-----|
| TIPI-TR (Atak, 2013) | 10 | 2 min | alpha .81–.86 | Primary screening |
| Mobility supplement | 2–5 | 30s | — | Sensation seeking + modes |
| BFI-2-XS (Cemalcilar et al., 2021) | 15 | 3 min | Validated (nationally representative) | Backup / convergent validity |

**TIPI-TR scoring:** Items 1,3,5,7,9 direct; Items 2,4,6,8,10 reversed (R = 8 - raw). Traits: E = avg(1, 6R), A = avg(2R, 7), C = avg(3, 8R), N = avg(4, 9R), O = avg(5, 10R). Normalize: (score - 1) / 6 → [0, 1].

## End-to-End Pipeline

```
Survey (15 items, 2 min)
  → TIPI-TR scoring (reverse items, normalize [0,1])
  → PersonaProfile (O, C, E, A, N, SS)
  → K-means → archetype (Euclidean distance, < 1ms)
  → MNL: beta_k = beta_0k + Sum gamma_kj . Psi_j → 8 weights
  → A* pathfinding → top-K routes
  → (Optional) LLM re-ranking (GPT-4o-mini, persona-conditioned)
  → Route recommendation
```

## LLM Re-Ranking Agent

- GPT-4o-mini with structured prompt: persona description + current conditions + K candidate routes
- Temperature = 0.0 for deterministic output; JSON schema format
- **Group-and-distill:** 1 LLM call per (archetype × context) pair → 90%+ cache hit rate
- Cost: ~$57–189 per simulation campaign (OpenCity approach)
- Deterministic MNL handles core routing; LLM adds weather, events, time-of-day context

\newpage

# Chapter 5: Simulation Experiments

## Experiment 1: Baseline vs Persona-Weighted (30 runs × 2,000 agents)

| Metric | Result |
|--------|--------|
| Statistical tests significant | **9/9 at p < 0.001** |
| Overall alignment improvement | +0.43% (d = 0.149 agent-level) |
| Run-level effect size | **d = 10.3** (highly consistent across runs) |
| Reserved archetype benefit | **d = 1.563** (most underserved by default) |

**Elevation integration:** SRTM 30m DEM with Tobler's hiking function. Walk time increases ~58s on average. Persona advantage maintained with terrain data (+0.0027 alignment, p < 0.001).

## Experiment 2: Fleet Rebalancing (30 runs)

Persona-predictive positioning vs demand-density: **-21.4% wait time** (d = -0.747, p = 0.005)

## Experiment 3: Behavioral Load Balancing (30 runs)

Route agreeable agents via alternatives; protect anxious agents: **-17% peak congestion** (d = -3.587)

## Experiment 4: Multi-Modal Transport (10 runs × 2,000 agents)

Five-layer graph (walk/bicycle/scooter/shuttle/car) with delta matrix for mode choice:

| Mode | O | C | E | A | N | SS |
|------|------|------|------|------|------|------|
| Walk | +0.10 | +0.05 | -0.05 | +0.05 | +0.10 | -0.05 |
| Bicycle | +0.15 | -0.05 | +0.10 | 0.00 | -0.15 | **+0.20** |
| Scooter | +0.10 | -0.10 | +0.05 | -0.05 | -0.10 | **+0.25** |
| Shuttle | -0.05 | **+0.15** | -0.10 | +0.10 | +0.05 | -0.10 |
| Car | -0.10 | +0.10 | -0.05 | -0.05 | **+0.15** | -0.15 |

**Multi-modal edge weight:** w(u,v) = t(u,v) + 0.3 × (1 - pi_mode) × t(u,v) + transfer_penalty

**Results:**

| Metric | Walk-Only | Multi-Modal | Change |
|--------|-----------|-------------|--------|
| Travel time | 2,158s | 1,236s | **-43%** |
| CO2/trip | 0g | 64.7g | +64.7g |
| Mode split | 100% walk | 62% walk, 35% scooter, 3% car | Scooter dominant |
| Bicycle adoption | — | **0%** | Terrain-driven (grade > 5%) |

![Mode split: walk-only vs multi-modal](analysis/figures/fig_mesa_mode_split.png)

![Time-emission trade-off across 10 runs](analysis/figures/fig_mesa_co2_time_tradeoff.png)

![Actual mode usage radar](analysis/figures/fig_mesa_mode_radar.png)

\newpage

# Chapter 6: Field Study — Real Data

## Phase 1 Screening Survey (March 26, 2026)

- **26 responses** in 16 hours — all Boğaziçi undergraduates
- **19 eligible** (73%) for Phase 2 pilot
- Instrument: TIPI-TR + 2 SS items + 4 mode preferences (< 3 min)

## Real vs Synthetic: A Dramatic Divergence

| Trait | Real (n=26) | Synthetic (n=2000) | Cohen's d |
|-------|-------------|-------------------|-----------|
| **Extraversion** | **0.779** | **0.486** | **+1.858** |
| **Sensation Seeking** | **0.728** | **0.477** | **+1.194** |
| Agreeableness | 0.699 | 0.559 | +1.103 |
| Openness | 0.753 | 0.616 | +0.833 |
| Conscientiousness | 0.673 | 0.571 | +0.698 |
| Neuroticism | 0.359 | 0.428 | -0.422 |

**Conclusion: National norms cannot substitute for campus-specific data.**

![Trait distributions: real vs synthetic vs norms](analysis/figures/fig_real_vs_synthetic_traits.png)

## Archetype Distribution: Completely Different

| Archetype | Real | Synthetic |
|-----------|------|-----------|
| Social Navigator | **46%** | 12% |
| Explorer | **42%** | 20% |
| Efficient Commuter | 8% | 15% |
| Eco-Conscious | 4% | 45% |
| Anxious Walker | **0%** | 9% |

![Archetype comparison](analysis/figures/fig_real_vs_synthetic_archetypes.png)

![Trait means: real vs synthetic vs norms](analysis/figures/fig_real_vs_synthetic_means.png)

\newpage

## Delta Matrix Validation with Real Data

Spearman correlations (n=26) between personality traits and mode preferences:

**Result: 16/23 hypothesized signs confirmed (70%, p = 0.047 binomial test)**

Key significant findings:
- **Scooter ↔ Conscientiousness:** rho = -0.41, p = .036 (conscientious avoid scooters)
- **Bicycle ↔ Openness:** rho = +0.37, p = .062 (open people drawn to cycling)
- **Shuttle ↔ Openness:** rho = -0.38, p = .058 (open people avoid structured shuttle)

![Trait-mode correlation heatmap](analysis/figures/fig_trait_mode_correlation_heatmap.png)

![Delta validation: 16/23 confirmed](analysis/figures/fig_delta_validation.png)

## Campus-Calibrated Simulation

Re-running simulations with real Boğaziçi trait distributions:

| Condition | National | Boğaziçi | Cohen's d |
|-----------|----------|----------|-----------|
| Walk-only alignment | 0.714 | **0.733** | +41.5 *** |
| Multi-modal alignment | 0.458 | **0.465** | +12.7 *** |

Boğaziçi-calibrated personas benefit MORE from personalization because extreme trait profiles produce more differentiated weight vectors.

![National vs Boğaziçi-calibrated alignment](analysis/figures/fig_bogazici_calibrated_alignment.png)

## Mode Preference Validation

| Mode | Real Survey (1-7) | Simulation Share | Validated? |
|------|-------------------|-----------------|-----------|
| Walking | 4.04 (above neutral) | 62% | Yes |
| Shuttle | 2.96 | 0% | Partially |
| **Bicycle** | **1.58 (floor)** | **0%** | **Yes** |
| E-Scooter | 1.85 | 35% | Partially |

![Real mode preferences](analysis/figures/fig_real_mode_preferences.png)

\newpage

## Synthetic Baseline Results (Pilot Phase 2 — Planned)

| Metric | Control | Persona | Cohen's d | Sig |
|--------|---------|---------|-----------|-----|
| Deviation | 0.64 | 0.64 | 0.055 | ns |
| SUS | 48.9 | 50.4 | 0.235 | ns |
| NPS | -32.4 | -2.8 | 0.458 | ns |
| **Satisfaction** | **4.59** | **5.14** | **1.169** | *** |
| **Commercial viability** | **4.17** | **4.80** | **1.445** | *** |

Key insight: Persona routing doesn't change WHERE people walk but changes HOW THEY FEEL about their route.

## Longitudinal Tracking (D1–D14)

| Milestone | Retention Rate |
|-----------|---------------|
| Day 1 | 85% |
| Day 3 | 71% |
| Day 7 | 58% |
| Day 14 | 44% |

Repeat TIPI-TR rate: 29% (n=23). ICC(2,1) trait stability assessment confirms psychometric profiles remain stable during the study period.

\newpage

## Pilot Application: User Flow

The Rota pilot app (Streamlit) guides participants through a 6-step flow: Login → Survey → Persona → Route → GPS → Post-Survey. Key features include KVKK consent, multi-modal route toggle (walk vs scooter+shuttle), interactive campus map, and real-time GPS tracking with 50m spatial cloaking.

**Step 1 — Login:** Participants enter a pre-assigned 6-character code. The system looks up their A/B group assignment from Supabase.

![Login page with participant code entry](data/app_images/app_01_login.png)

**Step 2 — KVKK Consent & Onboarding:** Turkish-language KVKK privacy notice with mandatory consent checkbox before proceeding.

![Welcome page with KVKK consent](data/app_images/app_02_welcome_kvkk.png)

**Step 3 — Personality Survey:** TIPI-TR (10 items, 7-point Likert) + 5 mobility preference items. Completion time < 3 minutes.

![TIPI-TR personality survey](data/app_images/app_03_survey_tipi.png)

![Mobility preference items](data/app_images/app_04_survey_mobility.png)

**Step 4 — Persona Result:** Archetype classification with 6 trait scores displayed as percentages.

![Persona profile — Explorer archetype](data/app_images/app_05_persona_result.png)

**Step 5 — Route Recommendation:** Origin/destination selection from real campus buildings (harita.bogazici.edu.tr verified coordinates). Walk-only vs multi-modal toggle.

![Route selection with walk/multi-modal toggle](data/app_images/app_06_route_select.png)

![Interactive campus map with recommended route](data/app_images/app_07_route_map.png)

**Multi-modal routes** show walk + scooter + shuttle segments with time, distance, CO₂, monetary cost, and persona alignment score.

![Multi-modal route options](data/app_images/app_08_multimodal_routes.png)

![Route cards with mode segments and metrics](data/app_images/app_09_route_cards.png)

**Step 6 — GPS Tracking & Post-Survey:** Optional GPS consent with real-time tracking (50m KVKK grid cloaking). Post-study SUS usability scale (10 items), satisfaction, and NPS.

![GPS tracking with 50m privacy cloaking](data/app_images/app_10_gps_tracking.png)

![Post-study SUS usability survey](data/app_images/app_11_post_survey.png)

\newpage

# Chapter 7: Infrastructure Design Outcomes

## The Design Pipeline

```
2-min Survey → Personality Profile → Archetype
  → Gamma Matrix → Route Weights (WHAT attributes matter to WHO)
  → Delta Matrix → Mode Preferences (WHO uses WHAT mode)
  → Simulation (2,000 agents) → Demand Heatmap per Zone per Mode
  → P-Median Optimization → WHERE to Place Infrastructure
  → Design Criteria (AASHTO/NACTO/TSE) → HOW to Build
  → CE KPIs → WHY to Build (cost-benefit justification)
```

## Network Suitability by Mode

| Mode | Suitable Network | Max Grade | Constraint |
|------|-----------------|-----------|------------|
| **Bicycle** | **53%** | 5% sustained (AASHTO) | Stairs + steep hillside |
| **E-Scooter** | **76%** | 10% sustained (NACTO) | Stairs only |
| Shuttle | 49% | 8% (AASHTO Green Book) | Road-type edges only |
| Car | 75% | — | Road-type, no stairs |

The **23-point gap** (76% vs 53%) quantifies exactly why scooters work and bicycles don't on this campus.

![Network suitability by mode](analysis/figures/fig_infra_suitability_summary.png)

![Edge grade distribution with AASHTO/NACTO thresholds](analysis/figures/fig_infra_grade_distribution.png)

## Design Criteria (Transport Engineering Standards)

| Parameter | Bicycle (AASHTO) | Scooter (NACTO) | Pedestrian (TSE) |
|-----------|-----------------|-----------------|-----------------|
| Max sustained grade | 5% | 10% | 8.33% (ramp) |
| Min lane width | 1.5m | 1.2m | 1.8m (sidewalk) |
| Min lighting | — | — | 50 lux recommended |
| Dock/station spacing | — | 300m | — |
| Design speed | 20 km/h | 25 km/h | — |
| Surface | Asphalt/concrete | Asphalt/concrete/paving | Non-slip, even |

\newpage

\newpage

## Persona-Driven Placement Optimization

Three scenarios: current vs uniform-demand vs **persona-demand** placement:

| Mode | Current | Uniform | Persona | Gain |
|------|---------|---------|---------|------|
| Scooter docks | 0.716 | 0.808 | **0.815** | +13.9% |
| Bike stations | 0.720 | 0.808 | **0.815** | +13.3% |
| Parking lots | 0.402 | 0.575 | **0.572** | +42.2% |

![Scooter dock placement: 3 scenarios with 200m coverage](analysis/figures/fig_infra_placement_scooter.png)

![WHO uses WHAT: archetype mode demand heatmap](analysis/figures/fig_infra_archetype_mode_demand.png)

## Scooter Dock Recommendations (Specific Coordinates)

| # | Location | Lat | Lon | Demand | Rationale |
|---|----------|-----|-----|--------|-----------|
| 1 | Albert Long Hall | 41.0840 | 29.0500 | 0.364 | Central campus hub |
| 2 | North Dorms | 41.0873 | 29.0429 | 0.364 | Dorm-to-class corridor |
| 3 | North Gate | 41.0901 | 29.0421 | 0.182 | Inter-campus connector |
| 4 | Hisar Campus | 41.0888 | 29.0511 | 0.091 | Hisar-South connector |
| 5 | Cafeteria | 41.0847 | 29.0472 | 0.364 | Lunch demand hotspot |
| 6 | South Gate | 41.0797 | 29.0494 | 0.091 | Campus entry point |
| 7 | **Engineering** | **41.0858** | **29.0441** | **0.455** | **HIGHEST demand** |
| 8 | South Dorms area | 41.0861 | 29.0413 | 0.364 | Evening return corridor |

![Coverage comparison: 3 scenarios](analysis/figures/fig_infra_coverage_comparison.png)

\newpage

## Civil Engineering KPI Dashboard

| # | KPI | Value | Unit | Design Action |
|---|-----|-------|------|--------------|
| 1 | **Person-hours saved** | **2,397** | hrs/day | 15.4 min/trip × 9,360 routable trips |
| 2 | Net CO₂ impact | +33.7 | kg/day | Offset 6.1 t/year for net-zero |
| 3 | Scooter mode share | 8% | year-1 projected | Conservative, gradual from ~2% |
| 4 | Pedestrian LOS | A → A | HCM grade | Adequate; prevents future degradation |
| 5 | Equity (Gini) | **0.007** | coefficient | Near-zero = equitable service |
| 6 | **Docks needed** | **23** | docks (Year 1) | 230 scooters, phased 8+8+7 over 3 years |
| 7 | Trip generation | +328 | trips/day | +3.5% induced demand |
| 8 | Coverage score | 0.815 | persona-optimized | +13.9% from current |

**Key findings:**
- At conservative 8% year-1 adoption: **23 scooter docks** with 230 scooters serve ~749 daily trips
- Phased deployment: 8 docks Year 1 (high-demand corridors) → 8 Year 2 → 7 Year 3
- Persona-aware routing achieves **Gini = 0.007** (near-perfect equity across personality types)
- **2,397 person-hours/day** saved → 431K person-hours/year (245 FTE equivalent)

![KPI Dashboard](analysis/figures/fig_ce_kpi_dashboard.png)

\newpage

# Summary of All Results

| Experiment | Key Metric | Effect | Sig |
|-----------|-----------|--------|-----|
| Exp 1: Persona routing | Alignment | +0.43% (d=0.149) | 9/9 *** |
| Exp 2: Fleet rebalancing | Wait time | -21.4% (d=-0.747) | ** |
| Exp 3: Load balancing | Congestion | -17% (d=-3.587) | *** |
| Exp 4: Multi-modal | Travel time | -43% | *** |
| Field (synthetic) | Satisfaction | d=1.169 | *** |
| Field (synthetic) | Commercial | d=1.445 | *** |
| Delta validation | Sign match | 70% (16/23) | * (p=.047) |
| Calibration | Alignment | +0.019 (d=+41.5) | *** |

## Seven Contributions

1. **MNL cost function** with gamma matrix (8×6) — personality → routing weights
2. **Agent-based simulation** — 2,000 agents, 4 experiments, Mesa 3.5
3. **Multi-modal extension** — delta matrix (5×6) for mode choice
4. **Real data validation** — 26 Phase 1 responses, 70% delta confirmation
5. **Campus-calibrated simulation** — Boğaziçi-specific distributions
6. **Infrastructure design** — persona-driven p-median with specific coordinates
7. **CE KPI synthesis** — 8 metrics connecting personality to campus planning

\newpage

# Current Status & Next Steps

## Completed

- 4 simulation experiments (walk-only, fleet, congestion, multi-modal)
- Phase 1 survey (26 responses, 19 eligible)
- Delta matrix validation (70% confirmed, p=.047)
- Campus-calibrated sensitivity analysis
- Infrastructure design with placement recommendations + design criteria
- CE KPI dashboard (8 metrics)
- Thesis v3: 2,379 lines, 7 chapters + 7 appendices, ~120 pages
- Codebase: 112 files, ~20K LOC, 422 tests passing

## Next Steps

| Timeline | Task |
|----------|------|
| April 2026 | Phase 2 pilot deployment + 2-week field study with GPS tracking |
| May 2026 | Real field data analysis; replace synthetic baseline with real results |
| June 2026 | Final thesis revision + defense |

## References (Selected)

Anable (2005), Atak (2013), Cemalcilar et al. (2021), Guo & Rao (2008), Kazil et al. (2020), Liu et al. (2025), McFadden (1974), Ory & Mokhtarian (2005), Prato (2009), Quercia et al. (2014), Train (2009), Wang et al. (2025), Yan et al. (2024), Zuckerman (1994)
