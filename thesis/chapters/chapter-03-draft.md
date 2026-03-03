# Chapter 3: System Architecture and Implementation

## 3.1 Overview

This chapter describes the technical architecture of the Rota platform: a psychometric-aware campus mobility optimization system. The system comprises four layers: (1) a campus digital twin built from OpenStreetMap data, (2) a persona model that maps Big Five personality traits to routing preferences using multinomial logit (MNL) formulation, (3) an agent-based simulation framework, and (4) a persona-weighted pathfinding engine.

## 3.2 Campus Digital Twin

### 3.2.1 Data Source and Extraction

The campus graph is constructed from OpenStreetMap (OSM) pedestrian network data for Bogazici University, Istanbul, covering four sub-campuses: South Campus (Bebek), North Campus (Hisarustu), Hisar Campus, and Ucaksavar Campus. The bounding box spans coordinates (29.0363, 41.0780) to (29.0573, 41.0918).

Data extraction uses OSMnx 2.x (Boeing, 2024) with the "walk" network type, retaining all connected components and truncating by edge. Additional OSM tags are captured: `surface`, `covered`, `lit`, `width`, `incline`, `step_count`.

### 3.2.2 Graph Schema

The resulting NetworkX MultiDiGraph contains:

- **740 nodes**: Intersections and path endpoints with attributes (x, y, elevation)
- **1,892 edges**: Pedestrian paths with attributes:
  - `length` (meters), `walk_time_s` (grade-adjusted), `grade` (slope)
  - `highway` (OSM type: footway, steps, residential, path, etc.)
  - `surface` (asphalt, gravel, etc.), `is_steps` (boolean)
  - 8 routing attributes: scenic_score, crowding_level, weather_exposure, safety_lighting

**[Figure 3.1: Campus graph visualization — nodes colored by highway type, edges colored by scenic score]**

See `analysis/figures/campus_graph_overview.png`.

### 3.2.3 Edge Annotation Pipeline

Each edge receives eight attributes that feed into the cost function:

1. **Travel time** — Grade-adjusted using Tobler's hiking function approximation: `walk_time = length / speed × (1 + 3 × grade²)`
2. **Scenic score** [0,1] — Assigned by highway type (paths/footways score higher than roads)
3. **Elevation gain** — Computed from edge grade and length; stairs receive fixed penalty
4. **Reliability** — Currently uniform (1.0); will incorporate real-time data in Phase 2
5. **Carbon emission** — Proportional to distance (walking baseline)
6. **Crowding level** [0,1] — Assigned by highway type and width
7. **Weather exposure** [0,1] — Covered paths score 0.1, exposed paths 0.9
8. **Safety lighting** [0,1] — From OSM `lit` tag; lit=yes → 0.9, no → 0.1, unknown → 0.5

### 3.2.4 Elevation Data

The campus terrain ranges from sea level (Bosphorus shore) to approximately 120m (Hisarustu plateau), with 84 stairway edges. Elevation data is sourced from SRTM 30m DEM (N41E029 tile), applied to nodes via OSMnx's raster elevation function.

*Note: SRTM DEM integration is pending. Current simulations use flat terrain.*

## 3.3 Persona Model

### 3.3.1 Psychometric Profile

Each agent's personality is represented as a 6-dimensional vector:

**Ψ = (O, C, E, A, N, SS)** ∈ [0, 1]⁶

Where O = Openness, C = Conscientiousness, E = Extraversion, A = Agreeableness, N = Neuroticism, SS = Sensation Seeking (from BSSS-8).

The primary instrument is the TIPI Turkish adaptation (Atak, 2013), validated on Turkish university students with internal consistency α = .81–.86.

### 3.3.2 MNL Weight Derivation

Routing weights are derived via multinomial logit formulation:

**βₖ(p) = β₀ₖ + Σⱼ γₖⱼ · Ψⱼ**

Where:
- β₀ ∈ ℝ⁸ — baseline intercepts (population-average preferences)
- γ ∈ ℝ⁸ˣ⁶ — personality × attribute interaction matrix (**primary thesis output**)
- Weights are floored at 10⁻⁴ and L1-normalized: Σₖ βₖ = 1

Phase 1 uses literature-derived γ coefficients; Phase 2 will estimate γ empirically from a discrete choice experiment (DCE) survey using Biogeme.

**[Figure 3.3: γ matrix heatmap showing personality-attribute interaction coefficients]**

See `analysis/figures/gamma_matrix_heatmap.png`.

### 3.3.3 Key Hypotheses Encoded in γ

| Personality Trait | Route Preference Hypothesis | γ Coefficient |
|---|---|---|
| High Neuroticism | Prioritizes fast, well-lit, low-crowding routes | γ(time,N)=0.35, γ(lighting,N)=0.20 |
| High Openness | Seeks scenic, novel routes | γ(scenic,O)=0.30 |
| High Conscientiousness | Prefers reliable, time-efficient routes | γ(reliability,C)=0.35, γ(time,C)=0.10 |
| High Agreeableness | Favors low-carbon transport options | γ(carbon,A)=0.25 |
| High Sensation Seeking | Tolerates steep terrain, accepts weather exposure | γ(elevation,SS)=-0.15 |

## 3.4 Cost Function

The route cost function for persona p and route r:

**C(r, p) = Σₖ βₖ(p) · fₖ(r)** where k = 1..8

The cost-transformed attribute vector fₖ applies inversions so that "lower cost = better":

- f₁ = T(r) — travel time [0,1]
- f₂ = 1 - S(r) — scenic score (inverted: high scenic = low cost)
- f₃ = E(r) — elevation gain [0,1]
- f₄ = 1 - R(r) — reliability (inverted)
- f₅ = K(r) — carbon emission [0,1]
- f₆ = W(r) — crowding level [0,1]
- f₇ = X(r) — weather exposure [0,1]
- f₈ = 1 - L(r) — safety lighting (inverted)

**[Figure 3.4: Weight profiles for 5 persona clusters showing divergent routing preferences]**

See `analysis/figures/persona_weight_profiles.png`.

## 3.5 Agent-Based Simulation

### 3.5.1 Framework

The simulation uses Mesa 3.5 (Project Mesa, 2024) with the following architecture:

- **CampusModel** — Manages the simulation clock (7:00–19:00, 1-minute steps), agent scheduling, and data collection
- **StudentAgent** — Represents a student with a PersonaProfile, assigned trips, and persona-weighted route selection

### 3.5.2 Demand Model

Agent trips follow a realistic campus schedule:

1. **Morning commute** (7:30–9:00): Dormitory/entrance → Academic building
2. **Lunch break** (11:30–13:00): Academic → Social/cafeteria
3. **Evening return** (15:00–18:30): Social/academic → Dormitory/entrance

Departure times are sampled from Gaussian distributions centered on class periods. O-D pairs are drawn from 11 campus zones (5 academic, 2 dormitory, 2 social, 2 entrance) weighted by capacity.

### 3.5.3 Route Selection

At departure time, each agent computes a persona-weighted shortest path using the A* algorithm with the persona-dependent edge weight function. The alignment score measures how well the computed route matches the agent's preferences: alignment = 1 - C(r, p).

### 3.5.4 Synthetic Persona Generation

For simulation studies, 2,000 synthetic personas are generated from multivariate normal distributions calibrated to Turkish university population norms. K-means clustering (K=5) identifies five persona types:

**[Figure 3.5: Persona cluster radar charts showing 5 distinct personality profiles]**

See `analysis/figures/persona_cluster_distribution.png`.

## 3.6 Pathfinding Engine

### 3.6.1 Persona-Weighted A*

The pathfinding engine uses NetworkX's A* implementation with a custom weight function. For each edge (u,v), the weight is:

**w(u,v) = Σₖ βₖ(p) · fₖ(u,v)**

This ensures that the shortest path reflects the agent's persona-specific preferences rather than just physical distance.

### 3.6.2 Top-K Paths

For route recommendation (beyond simulation), Yen's K-shortest paths algorithm generates K candidate routes, each scored by persona cost. These candidates can be further re-ranked by an LLM agent (Chapter 5).

**[Figure 3.6: Three routes for three distinct personas between the same O-D pair]**

See `analysis/figures/persona_route_comparison.png`.

## 3.7 Summary

The system architecture integrates psychometric theory with network optimization through a clean separation of concerns: the persona model translates personality into routing weights, the cost function applies those weights to route attributes, and the simulation framework orchestrates agent decision-making at campus scale. The resulting pipeline supports both analytical experiments (controlled A/B simulation) and field studies (pilot app with real users).
