# LLM-Based Routing Agent Architecture: Research Findings

> Research date: 2026-03-03
> Purpose: Literature survey and architecture design for persona-aware campus mobility re-ranking agent
> Thesis: "Agent-Based Psychometric Route Optimization"

---

## Table of Contents

1. [GATSim (2025)](#1-gatsim-2025)
2. [LLMTraveler (Wang et al., 2024/2025)](#2-llmtraveler-wang-et-al-20242025)
3. [Optimal LLM Re-Ranking Architecture for Thesis](#3-optimal-llm-re-ranking-architecture-for-thesis)
4. [Local LLM Options](#4-local-llm-options)
5. [OpenCity Group-and-Distill Approach](#5-opencity-group-and-distill-approach)
6. [Prompt Templates](#6-prompt-templates)
7. [Implementation Recommendations](#7-implementation-recommendations)
8. [References](#8-references)

---

## 1. GATSim (2025)

**Paper**: Liu, Li, Ma. "GATSim: Urban Mobility Simulation with Generative Agents."
Transportation Research Part C, 2025. arXiv:2506.23306

**Repository**: https://github.com/qiliuchn/gatsim (Apache 2.0 license)

### 1.1 Architecture Overview

GATSim integrates three core components into a unified simulation loop:

```
+------------------------------------------------------------------+
|                     GATSim ARCHITECTURE                          |
+------------------------------------------------------------------+
|                                                                  |
|  +------------------+    +---------------------+                 |
|  | SIMULATION ENV   |    | URBAN MOBILITY      |                 |
|  |                  |    | FOUNDATION MODEL    |                 |
|  | - Discrete-time  |<-->| - Planning          |                 |
|  |   loop           |    | - Reactive behavior |                 |
|  | - Point-queue     |    | - Chatting          |                 |
|  |   traffic model  |    | - Reflection        |                 |
|  | - State persist  |    |   (multi-scale)     |                 |
|  +------------------+    +---------------------+                 |
|           |                       ^                              |
|           v                       |                              |
|  +------------------------------------------------+             |
|  |           GENERATIVE AGENT (per agent)          |             |
|  |                                                 |             |
|  |  +-------------+  +------------+  +----------+  |             |
|  |  | PERCEPTION  |  | PLANNING   |  | MEMORY   |  |             |
|  |  | - Traffic   |  | - Activity |  | SHORT:   |  |             |
|  |  | - Events    |  |   schedule |  |  Daily   |  |             |
|  |  | - Social    |  | - Mode     |  |  context |  |             |
|  |  |   state     |  |   choice   |  | LONG:    |  |             |
|  |  +-------------+  | - Path     |  |  Weekly  |  |             |
|  |                    |   select   |  |  summary |  |             |
|  |  +-------------+  +------------+  +----------+  |             |
|  |  | REFLECTION  |                                |             |
|  |  | - Immediate |  +------------+                |             |
|  |  | - Daily     |  | LLM ENGINE |                |             |
|  |  | - Long-term |  | Qwen 3 /   |                |             |
|  |  +-------------+  | GPT-4o     |                |             |
|  |                    +------------+                |             |
|  +------------------------------------------------+             |
+------------------------------------------------------------------+
```

### 1.2 Persona-Conditioned Agents

Agents are initialized with socioeconomic profiles synthesized by GPT-4o, capturing:
- Demographics (age, income, occupation)
- Lifestyle patterns
- Values and behavioral tendencies
- Evolving preferences shaped through experience

These profiles are injected into the system prompt and condition all LLM reasoning.

### 1.3 Memory System (Hierarchical)

**Two-tier architecture:**

| Tier | Content | Persistence | Format |
|------|---------|-------------|--------|
| Short-term | Daily plans, ongoing states, travel paths, immediate perceptions | Intra-day | Working memory (JSON) |
| Long-term | Weekly summaries, preferences, anticipated events, behavioral insights | Cross-day | ConceptNode structures |

**ConceptNode attributes**: text, semantic embeddings, keywords, spatial coverage,
temporal scope, importance score, timestamps, access history.

**Retrieval strategy** (multi-modal):
- Keyword matching (Jaccard similarity)
- Semantic search (FAISS embeddings)
- Spatial-temporal relevance (overlap coefficients)
- Recency weighting (exponential decay)

### 1.4 Multi-Scale Reflection

Three levels operating in a feedback loop:

1. **Immediate**: During reactive decisions, creates decision-history nodes
2. **Daily**: Synthesizes day experiences, identifies behavioral patterns
3. **Long-term**: Maintains evolving summaries across extended periods

Reflections feed back into subsequent planning cycles, enabling lifelong learning.

### 1.5 Open-Source Usability Assessment

| Aspect | Assessment |
|--------|-----------|
| License | Apache 2.0 -- fully permissive for thesis use |
| Default LLM | Qwen 3 via Alibaba DashScope (OpenAI-compatible API) |
| Swappable LLM | Yes, supports any OpenAI Chat Completions-compatible endpoint |
| Code maturity | "Ongoing project," but functional with Django web UI |
| Reusable components | Memory modules, cognitive architecture, prompt templates |
| Relevance to Rota | HIGH -- memory and reflection patterns directly applicable |

**Code structure of interest:**
```
gatsim/agent/cognitive_modules/perceive.py   --> perception pipeline
gatsim/agent/cognitive_modules/plan.py       --> activity planning
gatsim/agent/cognitive_modules/reflect.py    --> multi-scale reflection
gatsim/agent/llm_modules/                    --> LLM API + prompt templates
gatsim/agent/memory_modules/                 --> short-term + long-term memory
```

### 1.6 What to Borrow for Rota

- Memory retrieval strategy (multi-modal: keyword + semantic + spatial + recency)
- Reflection architecture (daily summaries informing next-day decisions)
- Persona-conditioning approach (profile in system prompt)
- ConceptNode structure for route experience storage

**What NOT to borrow**: Full simulation loop (we use Mesa), traffic physics
(we use NetworkX point-queue), and the full activity planning pipeline
(we only need route re-ranking, not activity generation).

---

## 2. LLMTraveler (Wang et al., 2024/2025)

**Paper**: Wang, Duan, He, Lyu, Chen, Zheng, Yao, Ma. "AI-Driven Day-to-Day Route Choice."
Transportation Research Part C, vol. 180, 105307, 2025. arXiv:2412.03338

**Repository**: https://github.com/georgewanglz2019/LLMTraveler

### 2.1 Architecture

```
+---------------------------------------------------------------+
|                   LLMTraveler ARCHITECTURE                    |
+---------------------------------------------------------------+
|                                                               |
|  DAILY SIMULATION LOOP (per agent, per day):                  |
|                                                               |
|  Step 1: RECEIVE          Step 2: REFLECT                     |
|  +------------------+     +-------------------------+         |
|  | Travel cost info |---->| EWMATT calculation      |         |
|  | from network     |     | EWMATTt = w*Tt +        |         |
|  +------------------+     |   (1-w)*EWMATTt-1       |         |
|                           | (w = 0.2 smoothing)     |         |
|                           +-------------------------+         |
|                                      |                        |
|                                      v                        |
|  Step 3: DECIDE (LLM CALL)                                   |
|  +-----------------------------------------------------+     |
|  | PROMPT = Profile + Task + Experience + Guidance      |     |
|  |                                                      |     |
|  | [Traveler Profile]                                   |     |
|  |   Name, personality (Big Five), risk preference,     |     |
|  |   demographics, selfishness                          |     |
|  |                                                      |     |
|  | [Task Description]                                   |     |
|  |   "Choose one route for today's commute"             |     |
|  |                                                      |     |
|  | [Travel Experience Memory]                            |     |
|  |   EWMATT per route + times each route chosen         |     |
|  |                                                      |     |
|  | [Thinking Guidance]                                   |     |
|  |   "Think step-by-step. Consider both well-traveled   |     |
|  |    and unexplored routes."                            |     |
|  |                                                      |     |
|  | [Output Format]                                       |     |
|  |   JSON: {reason: "...", route: N}                    |     |
|  +-----------------------------------------------------+     |
|                          |                                    |
|                          v                                    |
|                   Route Selection                             |
|                   + Update Memory                             |
+---------------------------------------------------------------+
```

### 2.2 Personality Traits and Experience Balance

The key innovation is that personality traits and learned experience JOINTLY determine
route choice within the LLM's reasoning process:

| Agent Archetype | Observed Behavior |
|-----------------|-------------------|
| Risk-averse (high N, high C) | Selects lowest-EWMATT route, prioritizes stability |
| Risk-neutral + extroverted | Balances data with "element of unpredictability" |
| Antagonistic + neurotic | Introduces randomness even when one route dominates |
| Agreeable + conscientious | Follows the group-optimal pattern, low switching |

The EWMATT smoothing factor (w=0.2) means: 20% weight on today's travel time,
80% on accumulated history. This prevents overreaction to single bad experiences.

### 2.3 Memory and Reflection Mechanisms

- **Memory**: Per-route EWMATT values + number of times each route was chosen
- **Reflection**: The EWMATT calculation IS the reflection mechanism -- a weighted
  moving average that captures both recency and accumulated experience
- **No explicit episodic memory**: Unlike GATSim, LLMTraveler uses only statistical
  summaries, not narrative memories

**Key insight for Rota**: LLMTraveler's memory is MINIMAL (just running averages).
For a campus with stable routes, this is sufficient. GATSim's rich memory is overkill
for route re-ranking (but useful for full activity simulation).

### 2.4 Open-Source LLM Alternatives

**Models tested in the paper:**

| Model | Params | Type | Performance |
|-------|--------|------|-------------|
| GPT-4o | >175B | Closed | Best alignment with human lab data |
| GPT-3.5-Turbo | 175B | Closed | Converges within 100 days (comparable to MNL) |
| LLaMA 3.1 70B | 70B | Open | Strong performance, near-GPT-3.5 level |
| Yi-Medium | 34B | Open | Competitive |
| LLaMA 3.1 8B | 8B | Open | EFFECTIVE -- "lightweight open-source LLMs can effectively replicate human-like route choice behavior" |

**Critical finding**: Smaller models showed MORE exploration behavior (higher route
switching), which the authors attribute to less RLHF "overconfidence." For a campus
route re-ranking task, this exploration behavior is actually DESIRABLE in early
simulation days and can be controlled via temperature.

**Convergence speed**: LLM-gpt35 converges in ~100 days vs. ~4,000 days for RL-based
methods -- a 40x efficiency gain. Even LLaMA 3.1 8B converges within reasonable bounds.

### 2.5 Implications for Rota

- LLaMA 3.1 8B is CONFIRMED viable for route choice tasks
- Personality traits in the prompt DO measurably affect route choice
- Simple statistical memory (EWMATT) is sufficient for route re-ranking
- The prompt structure (profile + task + experience + guidance + output format) is
  directly applicable to our re-ranker

---

## 3. Optimal LLM Re-Ranking Architecture for Thesis

### 3.1 System Architecture

```
+====================================================================+
|                ROTA LLM RE-RANKING PIPELINE                        |
+====================================================================+
|                                                                    |
|  INPUT LAYER                                                       |
|  +------------------+  +------------------+  +------------------+  |
|  | PERSONA PROFILE  |  | CONTEXT STATE    |  | TOP-K ROUTES     |  |
|  | - OCEAN scores   |  | - Time of day    |  | (from A*/Dijkstra)|  |
|  | - Mobility prefs |  | - Day of week    |  | - Route geometry  |  |
|  | - Risk attitude  |  | - Weather        |  | - Cost vector     |  |
|  | - Past choices   |  | - Campus events  |  | - Feature scores  |  |
|  +------------------+  | - Crowd level    |  +------------------+  |
|                        +------------------+                        |
|           |                    |                    |              |
|           v                    v                    v              |
|  +--------------------------------------------------------------+  |
|  |              PROMPT ASSEMBLY (src/llm/)                       |  |
|  |                                                               |  |
|  |  system_prompt = PERSONA_TEMPLATE.format(persona)             |  |
|  |  user_prompt   = RERANK_TEMPLATE.format(context, routes)      |  |
|  +--------------------------------------------------------------+  |
|                          |                                         |
|                          v                                         |
|  +--------------------------------------------------------------+  |
|  |              LLM INFERENCE                                    |  |
|  |                                                               |  |
|  |  LOCAL PATH:  Ollama (LLaMA 3.1 8B Q4_K_M)                   |  |
|  |       or                                                      |  |
|  |  API PATH:    GPT-4o-mini (structured outputs)                |  |
|  |                                                               |  |
|  |  Settings: temperature=0, response_format=json_schema         |  |
|  +--------------------------------------------------------------+  |
|                          |                                         |
|                          v                                         |
|  +--------------------------------------------------------------+  |
|  |              OUTPUT PARSER + LOGGER                           |  |
|  |                                                               |  |
|  |  Parse: ReRankResponse(ranked_routes, justifications)         |  |
|  |  Log:   prompt_hash, model_id, response, latency, tokens     |  |
|  |  Cache: persona_hash -> response (deterministic reuse)        |  |
|  +--------------------------------------------------------------+  |
|                          |                                         |
|                          v                                         |
|                 RANKED ROUTE LIST                                   |
|                 (with per-route justifications)                     |
+====================================================================+
```

### 3.2 System Prompt Design

See Section 6 for complete templates. Key design principles:

1. **Role anchoring**: "You are a campus mobility advisor" -- prevents hallucination
2. **Persona injection**: OCEAN scores + derived behavioral tendencies in natural language
3. **Constraint specification**: "You MUST rank ALL K routes. Do NOT invent new routes."
4. **Output schema enforcement**: JSON schema with required fields
5. **Reproducibility clause**: "Base your ranking ONLY on the provided data."

### 3.3 Context Injection Format

Structured JSON injection enables reliable parsing and reproducibility:

```json
{
  "context": {
    "timestamp": "2026-03-03T08:30:00+03:00",
    "day_of_week": "Tuesday",
    "weather": {
      "condition": "rainy",
      "temperature_c": 12,
      "wind_kph": 25
    },
    "campus_events": [
      {"name": "Graduation Ceremony", "location": "Main Hall", "crowd_level": "high"}
    ],
    "current_crowd_level": "moderate"
  },
  "persona": {
    "ocean": {"O": 0.72, "C": 0.85, "E": 0.45, "A": 0.68, "N": 0.31},
    "mobility_preferences": {
      "risk_attitude": "cautious",
      "scenic_preference": "moderate",
      "fitness_level": "average",
      "eco_consciousness": "high",
      "time_sensitivity": "high"
    },
    "history_summary": {
      "preferred_mode": "walking",
      "avg_commute_min": 12,
      "route_switching_rate": 0.15
    }
  },
  "routes": [
    {
      "id": "route_1",
      "label": "Main Boulevard Path",
      "mode": "walking",
      "distance_m": 850,
      "estimated_time_min": 11.2,
      "elevation_gain_m": 5,
      "scenic_score": 0.4,
      "reliability_score": 0.92,
      "carbon_g": 0,
      "crowd_exposure": "high",
      "shelter_coverage_pct": 30,
      "cost_vector": {"T": 0.45, "D": 0.35, "S": 0.40, "E": 0.15, "R": 0.92, "K": 0.0},
      "weighted_cost": 0.38
    },
    {
      "id": "route_2",
      "label": "Garden Shortcut",
      "mode": "walking",
      "distance_m": 620,
      "estimated_time_min": 8.5,
      "elevation_gain_m": 18,
      "scenic_score": 0.85,
      "reliability_score": 0.71,
      "carbon_g": 0,
      "crowd_exposure": "low",
      "shelter_coverage_pct": 10,
      "cost_vector": {"T": 0.32, "D": 0.25, "S": 0.85, "E": 0.55, "R": 0.71, "K": 0.0},
      "weighted_cost": 0.42
    }
  ]
}
```

### 3.4 Output Format

```json
{
  "ranking": [
    {
      "rank": 1,
      "route_id": "route_2",
      "justification": "Despite higher elevation, this agent's high conscientiousness (C=0.85) and time sensitivity favor the shorter 8.5-minute path. Low crowd exposure aligns with moderate extraversion (E=0.45). Rain makes the 10% shelter coverage a concern, but the 3-minute time saving outweighs this for a cautious, time-sensitive commuter."
    },
    {
      "rank": 2,
      "route_id": "route_1",
      "justification": "Higher reliability (0.92) appeals to the conscientious profile, but longer time (11.2 min) and high crowd exposure during a graduation ceremony event make this suboptimal today."
    }
  ],
  "confidence": 0.78,
  "key_factors": ["time_sensitivity", "crowd_avoidance", "event_awareness"]
}
```

### 3.5 Reproducibility Protocol for Academic Work

| Mechanism | Implementation |
|-----------|---------------|
| Temperature | 0.0 for all inference (deterministic decoding) |
| Seed parameter | Use OpenAI `seed` parameter where available |
| Fixed prompts | Version-controlled templates in `src/llm/templates/` |
| Response logging | Every call logged: `{prompt_hash, model_id, full_response, latency_ms, token_count, timestamp}` |
| Model pinning | Use dated snapshots: `gpt-4o-mini-2024-07-18`, not `gpt-4o-mini` |
| Structured outputs | Use `response_format: {"type": "json_schema", ...}` to enforce schema |
| Batch API | Use OpenAI Batch API for simulation runs (50% cost discount, deterministic) |
| Caching | Hash(persona + context + routes) -> cached response for identical inputs |
| Audit trail | SQLite log table with all prompts/responses for thesis appendix |

**Important caveat**: Even with temperature=0, LLM outputs are NOT perfectly
deterministic across different hardware or API versions. For thesis rigor:
- Run each experiment 3 times
- Report mean + std of ranking agreement (Kendall's tau)
- Log exact model version and API response IDs

### 3.6 Cost Estimation: 2,000 Agents

**Scenario**: 2,000 agents, 30-day simulation, each agent makes 2 route decisions/day

```
Calls per simulation run:
  2,000 agents x 2 decisions/day x 30 days = 120,000 LLM calls

Token estimate per call:
  System prompt:  ~400 tokens
  User prompt:    ~600 tokens (context + 5 routes)
  Output:         ~200 tokens
  Total per call: ~1,200 tokens (1,000 input + 200 output)

GPT-4o-mini pricing:
  Input:  120,000 x 1,000 tokens = 120M input tokens  x $0.15/1M = $18.00
  Output: 120,000 x 200 tokens   = 24M output tokens   x $0.60/1M = $14.40
  TOTAL per run: ~$32.40

With Batch API (50% discount):
  TOTAL per run: ~$16.20

With prompt caching (50% on repeated system prompts):
  System prompt tokens cached: ~48M tokens saved
  Additional savings: ~$3.60
  TOTAL per run with caching + batch: ~$12.60

Multiple experimental conditions (e.g., 5 configurations x 3 repetitions):
  15 runs x $12.60 = $189.00

Budget recommendation: $250 for full experimental campaign
```

**With group-and-distill (Section 5):**
  70% reduction in calls: 120,000 -> 36,000 calls
  Cost drops to: ~$3.78 per run, ~$56.70 for full campaign

---

## 4. Local LLM Options

### 4.1 Can a 7B-8B Model Handle Route Re-Ranking?

**YES -- confirmed by LLMTraveler results.**

Wang et al. (2025) explicitly tested LLaMA 3.1 8B Instruct on route choice and found
it "effectively replicate[s] human-like route choice behavior." Key findings:

- 8B models converge to equilibrium in route choice scenarios
- Performance is comparable to MNL and RL models
- Smaller models actually show MORE exploration (beneficial for diverse simulation)
- Structured output (JSON route selection) works reliably with instruction-tuned 8B models

**Route re-ranking is a SIMPLER task than route choice** -- we provide the candidate
routes and ask for ordering, not generation. This is well within 8B capability.

### 4.2 Ollama vs. vLLM for Local Deployment

| Aspect | Ollama | vLLM |
|--------|--------|------|
| **Setup complexity** | `brew install ollama && ollama pull llama3.1:8b` | Requires Python env, CUDA/Metal config |
| **Throughput (TPS)** | ~41 TPS peak (single-user: 28-35 TPS on M3 Pro) | ~793 TPS peak (GPU server) |
| **P99 latency** | 673ms at peak load | 80ms at peak load |
| **Concurrency** | Degrades rapidly >4 concurrent | Scales linearly to 64+ concurrent |
| **Apple Silicon** | Native Metal support | Limited Apple Silicon support |
| **Best for** | Single-developer prototyping, thesis work | Production deployment, batch processing |
| **API compatibility** | OpenAI-compatible REST API | OpenAI-compatible REST API |

**Recommendation for Rota thesis**: **Ollama** for development and small experiments,
because:
- One-command install on macOS
- Native Apple Silicon (Metal) support
- OpenAI-compatible API means zero code changes between local and cloud
- For 2,000 agents run sequentially, throughput is not the bottleneck

### 4.3 Performance: Local 7B vs. GPT-4o-mini

| Metric | LLaMA 3.1 8B (local) | GPT-4o-mini (API) |
|--------|----------------------|-------------------|
| **Route choice quality** | Confirmed viable (Wang et al.) | Gold standard for cost/performance |
| **Structured JSON output** | Reliable with instruction tuning | Native structured outputs |
| **Latency per call** | ~2-4 sec on M3 Pro | ~0.5-1.5 sec |
| **Cost per call** | $0 (electricity only) | ~$0.00027 |
| **Reproducibility** | Higher (local, deterministic seed) | API-dependent (slight variation) |
| **Context window** | 128K tokens | 128K tokens |
| **Instruction following** | ~92% accuracy on structured tasks | ~98% accuracy |
| **Personality sensitivity** | Moderate (less RLHF alignment) | High (strong persona adherence) |

### 4.4 Cost Savings Analysis

```
Full experimental campaign: 15 runs x 120,000 calls = 1,800,000 calls

GPT-4o-mini (Batch API + caching):
  Total: ~$189

LLaMA 3.1 8B (Ollama on M3 Pro):
  Total: $0 (API cost)
  Electricity: ~$2-3 for ~100 hours of inference
  Time cost: ~100 hours vs ~15 hours (6.7x slower)

Hybrid approach (recommended):
  Development + iteration: Ollama (free, fast feedback)
  Final experiment runs: GPT-4o-mini Batch API ($189)
  Validation subset: Run 10% of scenarios on both, compute agreement
  Total budget: ~$200
```

### 4.5 Apple Silicon Performance Estimates (LLaMA 3.1 8B Q4_K_M)

| Chip | GPU Cores | VRAM | Est. Tokens/sec | Time per 1,200-token call |
|------|-----------|------|------------------|---------------------------|
| M1 (8GB) | 7-8 | 5.5GB usable | 12-15 | ~5-6 sec |
| M2 (16GB) | 10 | 7GB usable | 18-22 | ~3-4 sec |
| M3 Pro (18GB) | 14 | 7GB usable | 28-35 | ~2-3 sec |
| M3 Max (36GB) | 30-40 | 7GB usable | 40-50 | ~1.5-2 sec |

**For 120,000 calls at ~3 sec/call on M3 Pro: ~100 hours per simulation run.**
Feasible for a single final run, but impractical for 15 runs. Use hybrid approach.

---

## 5. OpenCity Group-and-Distill Approach

**Paper**: Yan, Zeng, et al. "OpenCity: A Scalable Platform to Simulate Urban Activities
with Massive LLM Agents." arXiv:2410.21286, 2024.

**Repository**: https://github.com/tsinghua-fib-lab/OpenCity (MIT license)

### 5.1 Architecture

```
+================================================================+
|              OpenCity GROUP-AND-DISTILL PIPELINE                |
+================================================================+
|                                                                |
|  PHASE 1: IN-CONTEXT PROTOTYPE LEARNING (IPL)                 |
|  +----------------------------------------------------------+ |
|  | 1. Sample first M agents                                  | |
|  | 2. Cluster by static attributes:                          | |
|  |    - Age group, Gender, Income level                      | |
|  |    - Occupation, Education, Location type                 | |
|  | 3. LLM generates group descriptions                       | |
|  | 4. Remaining agents classified via similarity threshold T  | |
|  +----------------------------------------------------------+ |
|                          |                                     |
|                          v                                     |
|  PHASE 2: PROMPT DISTILLATION                                  |
|  +----------------------------------------------------------+ |
|  | For each cluster:                                         | |
|  | 1. SUMMARIZE: Extract shared attributes                   | |
|  | 2. EXTRACT: Identify common context                       | |
|  | 3. SHARE: Create shared prefix prompt                     | |
|  | 4. REWRITE: Append agent-specific suffixes                | |
|  |                                                           | |
|  | Result: 1 shared prefix + N individual suffixes           | |
|  |         (vs N complete independent prompts)               | |
|  +----------------------------------------------------------+ |
|                          |                                     |
|  PHASE 3: BATCH EXECUTION                                      |
|  +----------------------------------------------------------+ |
|  | - Grouped agents sent as single batched request           | |
|  | - IO multiplexing (epoll) for async LLM calls             | |
|  | - Connection pooling to reduce TCP overhead                | |
|  | - Multi-core CPU offloading for local computation          | |
|  +----------------------------------------------------------+ |
|                                                                |
|  EFFICIENCY GAINS:                                             |
|  - 70% reduction in LLM requests                              |
|  - 45.5% reduction in input tokens (via distillation)          |
|  - 50% total token reduction                                   |
|  - 600x acceleration in simulation time per agent              |
|  - 10,000 agents in 1 hour on commodity hardware               |
+================================================================+
```

### 5.2 Efficiency Gain for 2,000 Campus Agents

Applying OpenCity's reported gains to the Rota scenario:

```
WITHOUT group-and-distill:
  120,000 LLM calls per 30-day run

WITH group-and-distill (conservative estimates for campus):
  Campus agents are MORE homogeneous than city populations
  (students in same department, similar age, similar schedule)

  Expected clustering: 2,000 agents -> ~15-25 persona clusters
  (vs. OpenCity's city-scale clusters)

  Call reduction: 70-80% (campus homogeneity helps)
  Effective calls: 24,000 - 36,000 per run

  Token reduction: 45-50% per call
  Effective cost per run: $3.78 - $5.67 (GPT-4o-mini batch)

  Local LLM time: ~100 hours -> ~20-30 hours per run
```

**Campus-specific advantage**: University populations cluster extremely well:
- Freshman engineering students share similar schedules, buildings, personality distributions
- Faculty cluster by department and career stage
- Staff cluster by role and shift pattern

A campus with 2,000 agents might only need 20 distinct "prototype" agents,
with individual differences handled by suffix prompts.

### 5.3 Implementation Complexity

| Component | Effort | Complexity |
|-----------|--------|------------|
| Agent clustering (k-means on OCEAN + demographics) | 1-2 days | Low |
| Shared prompt prefix generation | 1 day | Low |
| Individual suffix template | 1 day | Low |
| Batch API integration | 1-2 days | Medium |
| Cache layer (same cluster + same context = same response) | 1 day | Low |
| **Total** | **5-7 days** | **Medium** |

### 5.4 Simplified Implementation for Rota

Instead of the full OpenCity IPL pipeline, Rota can use a simpler approach:

```python
# Simplified group-and-distill for campus agents
# 1. Cluster agents by OCEAN profile (k-means, k=20)
from sklearn.cluster import KMeans

ocean_vectors = np.array([[a.O, a.C, a.E, a.A, a.N] for a in agents])
kmeans = KMeans(n_clusters=20, random_state=42)
clusters = kmeans.fit_predict(ocean_vectors)

# 2. For each cluster, compute centroid persona
# 3. Run LLM re-ranking ONCE per cluster per context state
# 4. Assign cluster's ranking to all members
# 5. Optional: add noise based on individual deviation from centroid
```

This reduces 120,000 calls to: 20 clusters x 2 decisions/day x 30 days = 1,200 calls.
That is a **99% reduction**, at the cost of within-cluster behavioral uniformity.

**Hybrid approach**: Run full LLM calls for a 10% random sample (200 agents),
cluster-based calls for the remaining 90%. This provides both efficiency and
behavioral diversity for statistical analysis.

---

## 6. Prompt Templates

### 6.1 System Prompt (Persona-Aware Campus Routing Agent)

```
You are a campus mobility advisor for a Turkish university. Your role is to re-rank
a set of pre-computed walking routes based on the traveler's personality profile,
current conditions, and contextual factors.

## Traveler Profile

Name: {agent_name}
Personality (Big Five OCEAN, 0-1 scale):
  - Openness: {O:.2f} ({openness_description})
  - Conscientiousness: {C:.2f} ({conscientiousness_description})
  - Extraversion: {E:.2f} ({extraversion_description})
  - Agreeableness: {A:.2f} ({agreeableness_description})
  - Neuroticism: {N:.2f} ({neuroticism_description})

Mobility Preferences:
  - Risk attitude: {risk_attitude}
  - Scenic preference: {scenic_preference}
  - Fitness level: {fitness_level}
  - Eco-consciousness: {eco_consciousness}
  - Time sensitivity: {time_sensitivity}

Travel History Summary:
  - Preferred mode: {preferred_mode}
  - Average commute: {avg_commute_min} minutes
  - Route switching rate: {switching_rate:.0%} (how often they try new routes)

## Your Task

You will receive a set of {K} candidate routes and current conditions.
Rank ALL routes from best to worst FOR THIS SPECIFIC TRAVELER.

## Rules

1. Rank ALL {K} routes. Do not skip any.
2. Do NOT invent new routes or modify existing ones.
3. Your ranking should reflect THIS traveler's personality and preferences,
   not a generic optimal route.
4. Consider current weather, time, and campus events in your ranking.
5. Provide a brief justification for each ranking that references specific
   personality traits or contextual factors.
6. Output valid JSON matching the provided schema.
```

### 6.2 User Prompt Template (Per-Decision)

```
## Current Conditions

Time: {timestamp}
Day: {day_of_week}
Weather: {weather_condition}, {temperature_c}C, wind {wind_kph} km/h
Campus Events: {events_description}
Current Crowd Level: {crowd_level}

## Candidate Routes (pre-computed, ranked by weighted cost function)

{routes_json}

## Required Output

Rank these routes for the traveler described in your instructions.
Return a JSON object with this exact structure:

{{
  "ranking": [
    {{
      "rank": <integer starting from 1>,
      "route_id": "<route ID string>",
      "justification": "<1-2 sentences explaining why this rank, referencing personality traits or context>"
    }}
  ],
  "confidence": <float 0-1, how confident you are in this ranking>,
  "key_factors": ["<factor1>", "<factor2>", "<factor3>"]
}}
```

### 6.3 Persona Description Generator

Translate OCEAN scores to natural language for prompt injection:

```python
def describe_ocean(o: float, c: float, e: float, a: float, n: float) -> dict:
    """Convert OCEAN scores (0-1) to natural language descriptions."""
    def level(score: float) -> str:
        if score < 0.3: return "low"
        if score < 0.7: return "moderate"
        return "high"

    descriptions = {
        "openness_description": {
            "low": "Prefers familiar routes, dislikes surprises, values routine",
            "moderate": "Occasionally open to new paths but generally consistent",
            "high": "Enjoys exploring new routes, values scenic variety, adventurous"
        }[level(o)],
        "conscientiousness_description": {
            "low": "Relaxed about timing, flexible with schedule, spontaneous",
            "moderate": "Generally punctual but adaptable to changes",
            "high": "Highly punctual, plans ahead, values reliability and efficiency"
        }[level(c)],
        "extraversion_description": {
            "low": "Prefers quiet paths, avoids crowds, values solitude",
            "moderate": "Comfortable in moderate crowds, social but not seeking it",
            "high": "Enjoys busy paths, social interactions, energized by crowds"
        }[level(e)],
        "agreeableness_description": {
            "low": "Self-focused routing, prioritizes personal convenience",
            "moderate": "Balances personal needs with consideration for others",
            "high": "Eco-conscious, considerate of shared spaces, cooperative"
        }[level(a)],
        "neuroticism_description": {
            "low": "Calm, handles delays well, low stress about commute",
            "moderate": "Somewhat sensitive to delays and disruptions",
            "high": "Stress-prone, strongly prefers reliable routes, avoids uncertainty"
        }[level(n)]
    }
    return descriptions
```

### 6.4 Route Formatter

```python
def format_routes_for_prompt(routes: list[dict]) -> str:
    """Format top-K routes into structured text for the LLM prompt."""
    formatted = []
    for i, r in enumerate(routes, 1):
        formatted.append(f"""Route {i}: {r['label']}
  - Mode: {r['mode']}
  - Distance: {r['distance_m']}m | Time: {r['estimated_time_min']:.1f} min
  - Elevation gain: {r['elevation_gain_m']}m
  - Scenic score: {r['scenic_score']:.2f} | Reliability: {r['reliability_score']:.2f}
  - Crowd exposure: {r['crowd_exposure']}
  - Shelter coverage: {r['shelter_coverage_pct']}%
  - Carbon: {r['carbon_g']}g CO2
  - Weighted cost (persona-adjusted): {r['weighted_cost']:.3f}""")
    return "\n\n".join(formatted)
```

---

## 7. Implementation Recommendations

### 7.1 Phased Implementation Plan

```
PHASE 1: Foundation (Week 1-2)
  - Implement prompt templates in src/llm/templates/
  - Build LLM client with OpenAI-compatible interface (works with both
    GPT-4o-mini and Ollama)
  - Response parser with Pydantic schema validation
  - SQLite logging for all LLM calls

PHASE 2: Integration (Week 3-4)
  - Wire re-ranker into Mesa simulation loop
  - After A*/Dijkstra computes top-K routes, call re-ranker
  - Store re-ranked results in Supabase
  - Implement EWMATT-style memory (per-agent route experience)

PHASE 3: Optimization (Week 5-6)
  - Implement simplified group-and-distill (k-means on OCEAN)
  - Add caching layer (same cluster + same context = cached response)
  - Benchmark: local LLaMA 3.1 8B vs. GPT-4o-mini (Kendall's tau agreement)

PHASE 4: Experiments (Week 7-8)
  - Run simulation campaigns with GPT-4o-mini Batch API
  - Validate: does LLM re-ranking improve alignment scores vs. cost-function-only?
  - Statistical analysis for thesis chapters
```

### 7.2 Recommended Architecture Decision

```
DECISION: Dual-backend LLM re-ranker

Development:     Ollama + LLaMA 3.1 8B (free, local, fast iteration)
Experiments:     GPT-4o-mini Batch API (reproducible, structured outputs, logged)
Validation:      Run both on same 500-agent subset, report agreement metrics

Interface:       Single Python class with backend switch:
                 ReRanker(backend="ollama")  vs  ReRanker(backend="openai")

Both backends use identical prompt templates and output schemas.
```

### 7.3 Key Metrics to Report in Thesis

| Metric | What it measures |
|--------|------------------|
| Kendall's tau (LLM vs. cost function) | How much LLM re-ranking changes the original order |
| Alignment score improvement | Does re-ranking better match persona preferences? |
| Route choice distribution entropy | Does LLM produce realistic behavioral diversity? |
| Within-cluster ranking agreement | Validates group-and-distill approach |
| Cross-model agreement (local vs. API) | Validates open-source LLM viability |
| Latency per call (local vs. API) | Practical deployment considerations |
| Cost per simulation run | Reproducibility and scalability |

### 7.4 BibTeX Entries

```bibtex
@article{liu2025gatsim,
  title={GATSim: Urban Mobility Simulation with Generative Agents},
  author={Liu, Qi and Li, Can and Ma, Wanjing},
  journal={Transportation Research Part C: Emerging Technologies},
  year={2025},
  doi={10.1016/j.trc.2026.105XXX},
  note={arXiv:2506.23306}
}

@article{wang2025llmtraveler,
  title={AI-Driven Day-to-Day Route Choice},
  author={Wang, Leizhen and Duan, Peibo and He, Zhengbing and Lyu, Cheng
          and Chen, Xin and Zheng, Nan and Yao, Li and Ma, Zhenliang},
  journal={Transportation Research Part C: Emerging Technologies},
  volume={180},
  pages={105307},
  year={2025},
  doi={10.1016/j.trc.2025.105307},
  note={arXiv:2412.03338}
}

@article{yan2024opencity,
  title={OpenCity: A Scalable Platform to Simulate Urban Activities
         with Massive LLM Agents},
  author={Yan, Yuwei and Zeng, Qingbin and others},
  journal={arXiv preprint arXiv:2410.21286},
  year={2024}
}
```

---

## 8. References

- GATSim paper: https://arxiv.org/abs/2506.23306
- GATSim code: https://github.com/qiliuchn/gatsim
- LLMTraveler paper: https://arxiv.org/abs/2412.03338
- LLMTraveler code: https://github.com/georgewanglz2019/LLMTraveler
- OpenCity paper: https://arxiv.org/abs/2410.21286
- OpenCity code: https://github.com/tsinghua-fib-lab/OpenCity
- OpenAI pricing: https://platform.openai.com/docs/pricing
- Ollama vs vLLM benchmark: https://developers.redhat.com/articles/2025/08/08/ollama-vs-vllm-deep-dive-performance-benchmarking
- LLaMA 3.1 8B on Apple Silicon: https://localaimaster.com/blog/run-llama3-on-mac
- OpenAI structured outputs: https://developers.openai.com/api/docs/guides/structured-outputs/
