# Chapter 4: Psychometric Framework and LLM Agent

## 4.1 Overview

This chapter describes the psychometric engine that bridges personality assessment to campus routing behavior. The system implements a three-stage pipeline: (1) a validated survey instrument captures Big Five personality traits and mobility preferences, (2) a persona classifier assigns respondents to behavioral archetypes, and (3) an LLM-based re-ranking agent applies qualitative context to refine route suggestions. Together, these components transform the deterministic cost function from Chapter 3 into a context-aware, personality-adaptive routing system.

## 4.2 Survey Instrument

### 4.2.1 TIPI-TR: Ten-Item Personality Inventory (Turkish)

The primary psychometric instrument is the TIPI Turkish adaptation (Atak, 2013), a 10-item short-form measure of the Big Five personality traits. TIPI-TR was selected based on three criteria: (1) validated Turkish adaptation with the highest reported reliability of any TIPI worldwide (α = .81–.86), (2) completion time under 2 minutes, supporting high pilot participation rates, and (3) well-cited source (Archives of Neuropsychiatry).

Each item presents a pair of adjectives rated on a 7-point Likert scale (1 = Strongly disagree to 7 = Strongly agree). The 10 items yield five trait scores:

| Trait | Item (Direct) | Item (Reversed) |
|-------|--------------|-----------------|
| Extraversion (E) | 1: Dışa dönük, coşkulu | 6R: Çekingen, sessiz |
| Agreeableness (A) | 7: Sempatik, sıcakkanlı | 2R: Eleştirici, kavgacı |
| Conscientiousness (C) | 3: Güvenilir, disiplinli | 8R: Dağınık, dikkatsiz |
| Neuroticism (N) | 4: Endişeli, kolayca sinirlenen | 9R: Sakin, duygusal olarak dengeli |
| Openness (O) | 5: Yeni deneyimlere açık | 10R: Geleneksel, yaratıcı olmayan |

Reverse scoring applies the transformation R = 8 − raw. Each trait score is the mean of its two items, normalized to [0, 1] via (score − 1) / 6.

**Fallback instrument.** If TIPI-TR yields insufficient cluster separation (monitored during pilot), we deploy BFI-2-XS (Cemalcilar et al., 2021): a 15-item Big Five inventory validated on a nationally representative Turkish sample.

### 4.2.2 Mobility Supplement Items

Five additional 7-point Likert items capture mobility-specific preferences not measured by TIPI-TR:

| # | Turkish Text | English | Attribute |
|---|-------------|---------|-----------|
| 11 | Kampüste yeni yollar keşfetmekten hoşlanırım | I enjoy discovering new paths on campus | sensation_seeking |
| 12 | Her zaman en kısa yolu tercih ederim | I always prefer the fastest route | time_priority |
| 13 | Dik merdiven ve yokuşlardan kaçınırım | I avoid steep stairs and hills | elevation_avoidance |
| 14 | Kalabalık yollardan yürümek beni rahatsız etmez | Walking on crowded paths doesn't bother me | crowd_tolerance |
| 15 | Macera dolu güzergahları denemeyi severim | I like trying adventurous routes | sensation_seeking |

Items 11 and 15 jointly measure **sensation seeking** (SS), the sixth personality dimension in our model. Their average, normalized to [0, 1], completes the 6-trait PersonaProfile vector Ψ = (O, C, E, A, N, SS). The remaining items (12–14) provide supplementary mobility preference data for future weight refinement.

The full survey (15 items) targets a completion time under 3 minutes, measured empirically during the pilot study.

## 4.3 Persona Classification

### 4.3.1 Five Canonical Archetypes

Rather than treating each respondent as a unique personality vector, we cluster personas into five canonical archetypes. This serves three purposes: (1) interpretability for thesis analysis, (2) efficient LLM routing (one prompt template per archetype vs. per individual), and (3) alignment with the group-and-distill optimization strategy (see §4.5.3).

| Archetype | Turkish | Key Traits | Routing Behavior |
|-----------|---------|------------|-----------------|
| The Efficient Commuter | Verimli Yolcu | High C, low O | Fastest, most reliable routes |
| The Explorer | Kaşif | High O, high SS | Scenic, novel routes with elevation |
| The Anxious Walker | Tedbirli Yürüyüşçü | High N, low SS | Well-lit, flat, uncrowded routes |
| The Social Navigator | Sosyal Gezgin | High E, high A | Popular routes, crowd-comfortable |
| The Eco-Conscious | Çevreci | High A, moderate O | Green, low-carbon routes |

### 4.3.2 Classification Method

**Default mode.** Nearest-centroid assignment using Euclidean distance in 6-dimensional trait space. Centroids are defined from literature-based personality–behavior mappings. Confidence is computed via exponential decay: conf = exp(−2d), where d is the Euclidean distance to the assigned centroid.

**Fitted mode.** K-means clustering (k = 5, n_init = 10) fitted on the pilot participant population. Cluster labels are assigned by matching fitted centroids to the nearest default archetype. This mode activates once sufficient pilot data (n ≥ 50) is collected.

Classification latency is under 1 millisecond for a single persona, enabling real-time assignment from survey submission.

## 4.4 Cost Function Integration

### 4.4.1 MNL Weight Derivation

The persona profile feeds directly into the MNL weight derivation from Chapter 3:

$$\beta_k(\mathbf{p}) = \beta_{0k} + \sum_{j=1}^{6} \gamma_{kj} \cdot \Psi_j$$

where:
- $\beta_{0k}$ are baseline intercepts (8 values, one per route attribute)
- $\gamma_{kj}$ is the personality × attribute interaction matrix (8 × 6)
- $\Psi_j$ are the six personality traits from the survey

Weights are floored at $10^{-4}$ (preventing sign reversal) and normalized: $\sum_k \beta_k = 1$.

### 4.4.2 Phase Transition

- **Phase 1** (current): γ coefficients derived from literature hypotheses (e.g., high Neuroticism → increased weight on time, lighting, crowding).
- **Phase 2** (after DCE survey): γ estimated empirically via Biogeme from Discrete Choice Experiment responses, using the methodology documented in the MNL survey instrument design (see Appendix B).

The WeightConfig dataclass supports JSON serialization, enabling seamless transition from Phase 1 to Phase 2 coefficients without code changes.

## 4.5 LLM Re-Ranking Agent

### 4.5.1 Architecture

The deterministic pipeline (survey → persona → weights → A* pathfinding) produces top-K candidate routes ranked by persona-weighted cost. The LLM agent applies a second-pass re-ranking that incorporates qualitative context unavailable to the cost function:

```
Top-K routes (A*)  ──┐
Persona profile    ──┤──→  LLM Re-Ranker  ──→  Final ranked routes
Routing context    ──┘     (GPT-4o-mini)        + justifications
```

**Routing context** includes:
- Current weather conditions and temperature
- Time of day and daylight status
- Campus events (construction, ceremonies, closures)
- Special notes (temporary path closures, elevator outages)

### 4.5.2 Prompt Design

The system prompt establishes the agent's role as a Bogazici University campus mobility assistant. The user prompt follows a structured template with five sections:

1. **Persona** — Archetype name, description, and trait vector
2. **Current Conditions** — Weather, time, darkness, events
3. **Candidate Routes** — Route metrics (distance, time, elevation, scenic score, steps, cost)
4. **Output Format** — JSON schema with route_index, score [0, 1], and justification

Temperature is fixed at 0.0 for deterministic outputs in experimental settings. All responses are logged with timestamps, token counts, and full prompts for reproducibility analysis.

### 4.5.3 Cost Optimization

Following GATSim (2024) and OpenCity (2024), we implement a group-and-distill strategy to minimize API costs:

- **Clustering**: 5 archetypes × limited unique contexts → bounded number of unique prompts
- **Caching**: Identical (archetype, context, route_set) triples return cached results
- **Batch API**: GPT-4o-mini Batch API for simulation experiments (~50% cost reduction)
- **Budget**: Estimated ~$57–189 for a 15-run experimental campaign

### 4.5.4 Deterministic–Probabilistic Separation

A key architectural decision is the separation between deterministic and probabilistic components:

| Component | Type | Reproducibility |
|-----------|------|-----------------|
| Survey scoring | Deterministic | Exact |
| Persona classification | Deterministic | Exact |
| MNL weight derivation | Deterministic | Exact |
| A* pathfinding | Deterministic | Exact (given graph) |
| LLM re-ranking | Probabilistic | Logged (temperature=0) |

This separation ensures that the core routing pipeline is fully reproducible, with the LLM agent providing an optional enhancement layer whose outputs are always logged and auditable.

## 4.6 End-to-End Pipeline

The complete flow from survey to route suggestion:

1. User completes 15-item survey (TIPI-TR + mobility) via Streamlit or API
2. Scoring: raw responses → OCEAN scores + sensation_seeking → PersonaProfile
3. Classification: PersonaProfile → nearest archetype (< 1ms)
4. Weight derivation: PersonaProfile × WeightConfig → MobilityWeights (MNL)
5. Pathfinding: origin + destination + MobilityWeights → top-K routes (A*)
6. (Optional) LLM re-ranking: top-K + context → final rankings + justifications
7. Route delivery via FastAPI response or Streamlit visualization

The pipeline is implemented as a modular chain across four Python modules: `survey.py` → `classifier.py` → `persona.py` → `pathfinding.py` (→ `reranker.py`). Each module has independent tests, enabling isolated validation.

**[Figure 4.1: End-to-end pipeline diagram — survey → scoring → classification → weights → pathfinding → LLM re-ranking]**

## 4.7 Summary

This chapter presented the psychometric framework that personalizes campus routing. The TIPI-TR instrument, validated in Turkish with strong reliability, captures personality traits in under 3 minutes. Five canonical archetypes provide interpretable persona categories. The MNL formulation maps personality to routing weights through a theoretically grounded interaction matrix. The LLM agent adds qualitative context awareness while maintaining the core pipeline's deterministic reproducibility. Chapter 5 describes the experimental design that evaluates whether this personalization improves route alignment and user satisfaction.
