---
title: "Psychometric Campus Mobility Design"
author: "Çağatay Kenter & Bora Akbaş"
date: "Boğaziçi University — Progress Report — March 2026"
---

## The Problem & Our Approach

- Every navigation app gives the **same route** to every user
- But personality predicts how people move
- We don't compete with Google Maps — they solve shortest-path perfectly
- **Our question:** "Given WHO you are, WHICH route makes you happiest?"
- **End goal:** Personality-segmented demand → WHERE to place infrastructure

**Two Research Questions:**

- **RQ1:** Can personality → routing weights via MNL → better outcomes?
- **RQ2:** Can personality demand → infrastructure placement (bike racks, scooter docks)?

## Why Boğaziçi University?

| Parameter | Value |
|-----------|-------|
| Students | ~17,000 (13K undergrad + 4K grad) |
| Staff | ~2,500 |
| Campus area | 167 ha (6 campuses), ~50 ha thesis scope |
| Elevation | 4–135m (steep hillside, 84 stairways) |
| Pedestrian network | 740 nodes, 1,892 edges |
| Daily routable trips | ~9,360 (ITE estimate) |

## Campus Walking Network

![740 nodes across 4 sub-campuses](analysis/figures/campus_graph_overview.png)

## Five Value Pillars

| # | Pillar | Explanation |
|---|--------|-------------|
| 1 | WHO moves, not just WHERE | Personality tells planners which infrastructure each group uses |
| 2 | Cold-start personalization | 2-min survey vs weeks of tracking |
| 3 | Equity | Standard routing underserves extreme profiles (d=1.563) |
| 4 | Subjective experience | Satisfaction gains without changing the physical path |
| 5 | Research primitives | Gamma/delta matrices testable by others worldwide |

## Literature Review: Four Research Gaps

| Strand | Key Papers | Gap |
|--------|-----------|-----|
| Route choice | McFadden (1974), Prato (2009) | No personality → weights |
| Personality & mobility | Ory & Mokhtarian (2005) | Correlations, never formalized |
| Agent-based modeling | Mesa (Kazil, 2020), GATSim (2025) | No campus ABM with psychometrics |
| Personalization | Quercia et al. (2014) | Reactive, not proactive |

## Core Equation: MNL Cost Function

$$C(r, p) = \sum_k \beta_k(p) \cdot f_k(r) \quad \text{where} \quad \beta_k(p) = \beta_{0k} + \sum_j \gamma_{kj} \cdot \Psi_j$$

- **8 route attributes:** time, scenic, elevation, reliability, carbon, crowding, weather, lighting
- **6 personality traits:** O, C, E, A, N, SS
- **Gamma matrix (8×6):** PRIMARY THESIS OUTPUT
- Alignment = 1 - C(r,p)

## The Gamma Matrix

| Attribute | O | C | E | A | N | SS |
|-----------|------|------|-------|------|------|-------|
| time | 0.00 | 0.10 | 0.00 | 0.00 | **0.35** | 0.00 |
| scenic | **0.30** | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| elevation | 0.00 | 0.00 | 0.00 | 0.00 | 0.20 | **-0.15** |
| reliability | 0.00 | **0.35** | 0.00 | 0.00 | 0.00 | 0.00 |
| carbon | 0.00 | 0.00 | 0.00 | **0.25** | 0.00 | 0.00 |
| crowding | 0.00 | 0.00 | **-0.15** | 0.00 | **0.25** | 0.00 |

High N → fast routes. High O → scenic. High SS → tolerates steep terrain.

## Worked Example: Explorer Persona

- **Persona:** O=0.85, C=0.40, E=0.60, A=0.55, N=0.30, SS=0.80
- Time weight: 0.230 → **0.184** (normalized)
- Scenic weight: 0.156 → **0.125**
- For route (T=0.6, S=0.8, E=0.3, R=0.7, K=0.1, W=0.5, X=0.4, L=0.6):
- **Cost = 0.236, Alignment = 0.764**

## Campus Digital Twin & Edge Annotations

| Attribute | How Computed |
|-----------|-------------|
| scenic_score | Highway type: footway=0.7, residential=0.4, primary=0.2 |
| crowding_level | Highway type + width |
| weather_exposure | Covered=0.1, tree-lined=0.4, exposed=0.9 |
| safety_lighting | OSM `lit` tag: yes=0.9, no=0.1, unknown=0.5 |
| elevation_gain | SRTM 30m DEM + Tobler's hiking function |
| travel_time | Edge length / 4.5 km/h × grade adjustment |

## Agent-Based Simulation (Mesa 3.5)

- **2,000 agents** × 3 trips = 6,000 routes per simulation day
- **11 campus zones:** 5 academic, 2 dormitory, 2 social, 2 entrance
- **3 daily trips:** Morning (08:00) → Lunch (12:00) → Evening (17:00)
- Each agent: PersonaProfile → MNL weights → A* shortest path
- Execution: ~30s per walk-only run, ~60s per multi-modal run

## Five Persona Archetypes

| Archetype | Key Traits | Route Preference |
|-----------|-----------|------------------|
| Efficient Commuter | High C (0.80) | Fastest, most reliable |
| Explorer | High O (0.80), SS (0.80) | Scenic, adventurous |
| Anxious Walker | High N (0.80) | Well-lit, flat, quiet |
| Social Navigator | High E (0.80), A (0.75) | Popular, social routes |
| Eco-Conscious | High A (0.80) | Green, low-carbon |

## Psychometric Framework: TIPI-TR + Pipeline

**TIPI-TR:** 10 items, 2 min, α = .81–.86 (highest TIPI worldwide)

**Pipeline:** Survey → Scoring → Classification → MNL weights → A* → (LLM re-rank) → Route

**LLM Agent:** GPT-4o-mini, temp=0.0, group-and-distill caching (90%+ hit rate)

## Experiment 1: Baseline vs Persona-Weighted

**Design:** 2,000 agents × 3 trips × 30 runs

| Result | Value |
|--------|-------|
| Statistical tests significant | **9/9 at p < 0.001** |
| Reserved archetype benefit | **d = 1.563** |
| Run-level effect size | **d = 10.3** |

## Experiments 2 & 3: Fleet & Congestion

**Exp 2 — Fleet Rebalancing:** Persona-predictive positioning → **-21.4% wait time** (d = -0.747)

**Exp 3 — Load Balancing:** Route agreeable agents via alternatives → **-17% congestion** (d = -3.587)

## Experiment 4: Multi-Modal Transport

5-layer graph (walk/bicycle/scooter/shuttle/car) with delta matrix:

| Metric | Walk-Only | Multi-Modal | Change |
|--------|-----------|-------------|--------|
| Travel time | 2,158s | 1,236s | **-43%** |
| CO2/trip | 0g | 64.7g | +64.7g |
| Mode split | 100% walk | 62% walk, 35% scooter, 3% car | |
| Bicycle | — | **0%** | Terrain-driven |

## Multi-Modal Results (Visuals)

![Mode split comparison](analysis/figures/fig_mesa_mode_split.png)

## Time-Emission Trade-off

![Time vs CO2 across 10 runs](analysis/figures/fig_mesa_co2_time_tradeoff.png)

## Phase 1: Real Survey Data (March 26, 2026)

- **26 responses** in 16 hours — all Boğaziçi undergrads
- **19 eligible** (73%) for Phase 2
- TIPI-TR + 2 SS items + 4 mode preferences (< 3 min)

## Real vs Synthetic: Dramatic Divergence

| Trait | Real | Synthetic | Cohen's d |
|-------|------|-----------|-----------|
| **Extraversion** | **0.779** | 0.486 | **+1.858** |
| **Sensation Seeking** | **0.728** | 0.477 | **+1.194** |
| Agreeableness | 0.699 | 0.559 | +1.103 |
| Openness | 0.753 | 0.616 | +0.833 |
| Neuroticism | 0.359 | 0.428 | -0.422 |

- **National norms ≠ campus reality**

![Trait means comparison](analysis/figures/fig_real_vs_synthetic_means.png)

## Archetype Distribution: Completely Different

| Archetype | Real | Synthetic |
|-----------|------|-----------|
| Social Navigator | **46%** | 12% |
| Explorer | **42%** | 20% |
| Anxious Walker | **0%** | 9% |

## Delta Matrix Validation: 70% Confirmed (p = 0.047)

- **16/23 hypothesized signs confirmed** with real data
- Scooter ↔ Conscientiousness: ρ = -0.41, p = .036 ★
- Bicycle ↔ Openness: ρ = +0.37, p = .062
- Shuttle ↔ Openness: ρ = -0.38, p = .058

![Correlation heatmap](analysis/figures/fig_trait_mode_correlation_heatmap.png)

## Campus-Calibrated Simulation

| Condition | National | Boğaziçi | d |
|-----------|----------|----------|---|
| Walk-only | 0.714 | **0.733** | +41.5 *** |
| Multi-modal | 0.458 | **0.465** | +12.7 *** |

- Extreme profiles → more differentiated weights → more benefit from personalization

## Mode Preference Validation

| Mode | Real Survey (1-7) | Simulation | Match? |
|------|-------------------|-----------|--------|
| Walking | 4.04 | 62% | ✓ |
| **Bicycle** | **1.58 (floor)** | **0%** | **✓** |
| Scooter | 1.85 | 35% | Partial |

## Synthetic Field Results (Phase 2 Planned)

| Metric | Control | Persona | d | Sig |
|--------|---------|---------|---|-----|
| **Satisfaction** | 4.59 | **5.14** | **1.169** | *** |
| **Commercial** | 4.17 | **4.80** | **1.445** | *** |
| Deviation | 0.64 | 0.64 | 0.055 | ns |

- Persona routing doesn't change WHERE people walk — changes HOW THEY FEEL

## Pilot Application: User Flow

The Rota pilot app guides participants through a 6-step flow:

![1. Login — Participant code entry + demo mode](data/app_images/app_01_login.png)

![2. Welcome + KVKK — Consent and study explanation](data/app_images/app_02_welcome_kvkk.png)

## Pilot App: Personality Survey

![3. TIPI-TR Survey — 10 personality items (7-point Likert)](data/app_images/app_03_survey_tipi.png)

![4. Mobility preferences — 5 supplementary items](data/app_images/app_04_survey_mobility.png)

## Pilot App: Persona Result

![5. Persona profile — Archetype + trait scores](data/app_images/app_05_persona_result.png)

## Pilot App: Route Recommendation

![6. Route selection — Origin/destination + walk/multi-modal toggle](data/app_images/app_06_route_select.png)

## Pilot App: Route Map & Cards

![7. Interactive campus map with recommended route](data/app_images/app_07_route_map.png)

## Pilot App: Multi-Modal Routes

![8. Multi-modal view — Walk + scooter + shuttle options](data/app_images/app_08_multimodal_routes.png)

![9. Route cards — Time, distance, CO2, alignment, mode segments](data/app_images/app_09_route_cards.png)

## Pilot App: GPS Tracking & Post-Survey

![10. GPS tracking — Real-time with 50m KVKK cloaking](data/app_images/app_10_gps_tracking.png)

![11. Post-study survey — SUS usability scale](data/app_images/app_11_post_survey.png)

## Infrastructure Design Pipeline

```
Survey → Personality → Archetype
  → Gamma → Route Weights (WHAT matters to WHO)
  → Delta → Mode Preferences (WHO uses WHAT)
  → Simulation → Demand Heatmap per Zone
  → P-Median → WHERE to Place Infrastructure
  → AASHTO/NACTO → HOW to Build
  → CE KPIs → WHY to Build
```

## Network Suitability by Mode

| Mode | Suitable | Max Grade | Constraint |
|------|----------|-----------|------------|
| **Bicycle** | **53%** | 5% (AASHTO) | Stairs + steep |
| **E-Scooter** | **76%** | 10% (NACTO) | Stairs only |
| Shuttle | 49% | 8% | Roads only |

- **23-point gap** (76% vs 53%) = why scooters work, bicycles don't

![Suitability summary](analysis/figures/fig_infra_suitability_summary.png)

## Persona-Driven Placement Optimization

| Mode | Current | Persona-Optimized | Gain |
|------|---------|-------------------|------|
| Scooter docks | 0.716 | **0.815** | +13.9% |
| Bike stations | 0.720 | **0.815** | +13.3% |
| Parking lots | 0.402 | **0.572** | +42.2% |

![3-scenario placement](analysis/figures/fig_infra_placement_scooter.png)

## CE KPI Dashboard

| KPI | Value | Unit |
|-----|-------|------|
| Person-hours saved | **2,397** | hrs/day |
| Net CO₂ | +33.7 | kg/day |
| Scooter mode share | 8% | year-1 |
| Pedestrian LOS | A → A | HCM |
| Equity (Gini) | **0.007** | near-zero |
| Docks needed | **23** | Year 1 |
| Trip generation | +328 | trips/day |
| Coverage | 0.815 | optimized |

## Summary: All Experiment Results

| Experiment | Effect | Sig |
|-----------|--------|-----|
| Persona routing | +0.43% alignment (d=0.149) | 9/9 *** |
| Fleet rebalancing | -21.4% wait time | ** |
| Load balancing | -17% congestion | *** |
| Multi-modal | -43% travel time | *** |
| Satisfaction (field) | d=1.169 | *** |
| Commercial (field) | d=1.445 | *** |
| Delta validation | 70% (16/23) | * |
| Calibration | +0.019 alignment | *** |

## Seven Contributions

1. MNL cost function with **gamma matrix** (8×6)
2. Agent-based simulation — 2,000 agents, 4 experiments
3. Multi-modal extension — **delta matrix** (5×6)
4. Real data validation — 70% delta confirmation
5. Campus-calibrated simulation
6. Infrastructure design — p-median with coordinates
7. CE KPI synthesis — 8 standard metrics

## Next Steps

| Timeline | Task |
|----------|------|
| **April 2026** | Phase 2 pilot deployment + 2-week field study |
| **May 2026** | Real field data analysis; replace synthetic baseline |
| **June 2026** | Final thesis revision + defense |

- Codebase: 112 files, ~20K LOC, 422 tests passing
