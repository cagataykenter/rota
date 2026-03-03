# SURVEY METHODOLOGY: MNL-Based Discrete Choice Experiment

## Psychometric-Aware Campus Mobility Routing Thesis

### Structured Guideline for Survey Instrument Design

---

## 1. THEORETICAL FOUNDATION: Random Utility Maximization (RUM)

### 1.1 Core Model

Every route choice is modeled as a utility-maximizing decision. Person `n` evaluates route `i` from choice set `C`:

```
U_in = V_in + ε_in
```

Where:

- `U_in` = Total utility of route i for person n
- `V_in` = Systematic (observable) utility component
- `ε_in` = Random error (iid Gumbel Type I distributed — this assumption gives us MNL)

### 1.2 Systematic Utility Decomposition

```
V_in = Σₖ βₖₙ · Xₖᵢ
```

Where:

- `Xₖᵢ` = Value of attribute k on route i (from DCE design)
- `βₖₙ` = Person n's sensitivity to attribute k (what we estimate)

### 1.3 THE THESIS INNOVATION — Personality-Parameterized β

Instead of estimating β as population-level constants, we model them as functions of the 24-parameter HyperPersona schema:

```
βₖₙ = βₖ₀ + Σⱼ γₖⱼ · Ψⱼₙ
```

Where:

- `βₖ₀` = Baseline attribute weight (population average)
- `γₖⱼ` = Interaction coefficient — how personality dimension j shifts sensitivity to route attribute k
- `Ψⱼₙ` = Person n's score on personality dimension j

**The γ coefficients are the PRIMARY THESIS OUTPUT.** They quantify exactly how much each personality dimension changes route preference for each attribute.

### 1.4 MNL Choice Probability

```
P(i|C)ₙ = exp(V_in) / Σⱼ∈C exp(V_jn)
```

This is the logit/softmax function. It converts utilities into choice probabilities.

### 1.5 Extension to Mixed Logit (MMNL)

To capture unobserved heterogeneity beyond personality:

```
βₖₙ ~ Normal(βₖ₀ + Σⱼ γₖⱼ · Ψⱼₙ, σₖ²)
```

The σₖ² term captures residual taste variation not explained by personality. This is where MLM (Multilevel Modeling) enters — repeated choices nested within persons.

---

## 2. DCE SURVEY INSTRUMENT ARCHITECTURE

### 2.1 Three-Block Survey Structure

The survey has three distinct blocks administered sequentially:

```
BLOCK A: Psychometric Battery (~12-15 min)
    → Produces Ψ vector per respondent

BLOCK B: Discrete Choice Experiment (~15-20 min)
    → Produces choice data for MNL estimation

BLOCK C: Context & Demographics (~5 min)
    → Produces covariates and moderators
```

### 2.2 BLOCK A — Psychometric Battery

#### Primary Instruments (Required)

| Instrument                             | Items | Time  | Dimension         | Turkish Validation       |
| -------------------------------------- | ----- | ----- | ----------------- | ------------------------ |
| TIPI Turkish                           | 10    | 2 min | Big Five (OCEAN)  | Atak (2013), α=.81-.86   |
| BFI-2-XS                               | 15    | 3 min | Big Five (OCEAN)  | Cemalcilar et al. (2021) |
| Brief Sensation Seeking Scale (BSSS-8) | 8     | 2 min | Sensation Seeking | Stephenson et al. (2003) |

**Dual Big Five strategy:** TIPI Turkish + BFI-2-XS both measure OCEAN. This gives:

- Convergent validity check (correlate the two)
- Fallback if one instrument underperforms
- More reliable composite scores by averaging

#### Extended Instruments (Recommended for full HyperPersona coverage)

| Instrument                               | Items | Time  | Dimension                                  |
| ---------------------------------------- | ----- | ----- | ------------------------------------------ |
| Short Dark Triad (SD3)                   | 27    | 5 min | Machiavellianism, Narcissism, Psychopathy  |
| Moral Foundations Questionnaire (MFQ-20) | 20    | 4 min | Care, Fairness, Loyalty, Authority, Purity |
| Traffic Locus of Control (T-LOC)         | 17    | 3 min | Internal/External traffic control beliefs  |

#### Pragmatic Recommendation for Thesis Timeline

**Minimum viable battery (25 items, ~5 min):**

- TIPI Turkish (10) + BFI-2-XS (15)
- This gives robust Big Five + Sensation Seeking coverage

**Full battery (97 items, ~18 min):**

- All instruments above
- Risk: survey fatigue, dropout, careless responding
- Mitigation: add 2 attention check items, use completion time filters

**Recommended middle ground (53 items, ~10 min):**

- TIPI Turkish (10) + BFI-2-XS (15) + BSSS-8 (8) + T-LOC (17) + 3 attention checks
- Covers the dimensions with strongest transport literature backing
- Dark Triad and Moral Foundations deferred to future product (not enough transport evidence to justify in thesis)

### 2.3 BLOCK B — Discrete Choice Experiment

#### 2.3.1 Route Attributes and Levels

Based on the campus digital twin edge attributes and literature:

| Attribute            | Levels                                          | Type         | Rationale                       |
| -------------------- | ----------------------------------------------- | ------------ | ------------------------------- |
| **Travel time**      | 5 min / 10 min / 18 min                         | Quantitative | Primary utilitarian factor      |
| **Mode**             | Walking / E-scooter / Shuttle                   | Categorical  | Multi-modal thesis core         |
| **Elevation gain**   | Flat (0-10m) / Moderate (10-30m) / Steep (30m+) | Ordinal      | Istanbul topography — critical  |
| **Route scenery**    | Concrete/indoor / Mixed / Green/park path       | Ordinal      | Openness/aesthetic sensitivity  |
| **Crowding level**   | Low / Medium / High                             | Ordinal      | Neuroticism/social anxiety link |
| **Weather exposure** | Fully covered / Partially covered / Open air    | Ordinal      | Risk aversion, neuroticism      |
| **Safety lighting**  | Well-lit / Mixed / Poorly lit                   | Ordinal      | Neuroticism, gender interaction |

**7 attributes × 3 levels each = 3^7 = 2,187 possible profiles**
Full factorial is impossible → use fractional factorial / D-optimal design

#### 2.3.2 Choice Set Structure

Each choice set presents **3 route alternatives** (unlabeled):

```
┌─────────────────────────────────────────────────────┐
│ Imagine you need to go from [Building A] to         │
│ [Building B] on campus. Which route would you       │
│ prefer?                                             │
│                                                     │
│         Route 1      Route 2      Route 3           │
│ Time:   5 min        12 min       18 min            │
│ Mode:   E-scooter    Walking      Shuttle           │
│ Hill:   Flat         Steep        Flat              │
│ Scene:  Concrete     Green path   Indoor            │
│ Crowd:  High         Low          Medium            │
│ Cover:  Open air     Partial      Fully covered     │
│ Light:  Well-lit     Mixed        Well-lit          │
│                                                     │
│ ○ Route 1    ○ Route 2    ○ Route 3    ○ None       │
└─────────────────────────────────────────────────────┘
```

**Design decisions:**

- **Unlabeled alternatives** (Route 1/2/3, not "Walking"/"Scooter") — prevents mode-loyalty bias contaminating attribute estimation
- **3 alternatives per set** — standard for transport DCE, allows IIA testing
- **"None" option** — captures opt-out behavior (important: some persona types may reject all options)
- **12 choice sets per respondent** — balances statistical efficiency with respondent fatigue
- **2 blocks of 6** — respondents assigned to one block (reduces to 6 choice sets per person if fatigue is a concern)

#### 2.3.3 Experimental Design Generation

**Tool options (in order of recommendation):**

1. **Ngene** (industry standard for transport DCE)
   - Generates D-optimal or Bayesian D-optimal designs
   - Handles MNL, Mixed Logit, Latent Class priors
   - Syntax example:

   ```
   ;alts = alt1, alt2, alt3
   ;rows = 36
   ;block = 3
   ;eff = (mnl,d)
   ;model:
   U(alt1) = b1 * time[5,10,18] + b2 * mode[0,1,2] + b3 * elev[0,1,2]
            + b4 * scene[0,1,2] + b5 * crowd[0,1,2] + b6 * cover[0,1,2]
            + b7 * light[0,1,2] /
   U(alt2) = b1 * time + b2 * mode + b3 * elev + b4 * scene
            + b5 * crowd + b6 * cover + b7 * light /
   U(alt3) = b1 * time + b2 * mode + b3 * elev + b4 * scene
            + b5 * crowd + b6 * cover + b7 * light
   ```

2. **R `idefix` package** (free, open-source)
   - Adaptive Bayesian D-optimal DCE design
   - Can update design in real-time based on responses (sequential design)
   - Integration: R script generates choice sets → export to survey platform

3. **Python `choiceDes`** (if staying pure Python)
   - Orthogonal array generation
   - Less sophisticated than Ngene but thesis-sufficient

4. **JMP (SAS)** — if university license available
   - GUI-based custom design
   - Good for pilot design, less flexible for Bayesian priors

**Recommended approach:**

- Use Ngene for the main D-optimal design (36 choice sets, 3 blocks of 12)
- If no Ngene license: use R `idefix` with flat priors for pilot, then update with Bayesian priors from pilot data for main study

#### 2.3.4 Sample Size Calculation

**Rule of thumb (Orme, 2010):**

```
N ≥ 500 × L / (S × A)
```

Where:

- N = minimum sample size
- L = maximum number of levels per attribute (3)
- S = number of choice sets per respondent (12)
- A = number of alternatives per set (3)

```
N ≥ 500 × 3 / (12 × 3) = 41.7 → minimum ~42 respondents
```

**BUT this is for main effects only.** For personality × attribute interactions (your thesis core), you need substantially more:

**Interaction-adjusted minimum:**

- 7 route attributes × 5 personality dimensions (OCEAN) = 35 interaction terms
- At 10 observations per parameter minimum: 350 / 12 choice sets ≈ 30 respondents
- With safety factor (3×): **~100 respondents minimum**
- **Recommended target: N = 200-300** for robust MMNL estimation with personality interactions

**Power analysis specifics:**

- Use `simchoice` (R) or Monte Carlo simulation in Biogeme
- Simulate data with expected effect sizes from literature (Ory & Mokhtarian 2005 found personality explains ~8-15% of travel preference variance)
- Target 80% power for detecting medium interaction effects (OR = 1.5)

### 2.4 BLOCK C — Context & Demographics

#### Required Variables

| Variable             | Type                     | Purpose                                  |
| -------------------- | ------------------------ | ---------------------------------------- |
| Age                  | Continuous               | Covariate                                |
| Gender               | Categorical              | Moderator (safety/lighting interactions) |
| Department/Faculty   | Categorical              | Cluster variable for MLM                 |
| Campus familiarity   | Ordinal (1-5)            | Route knowledge moderator                |
| Usual transport mode | Multi-select             | Revealed preference anchor               |
| Daily campus trips   | Count                    | Usage intensity                          |
| Physical mobility    | Binary (any limitation?) | Accessibility filter                     |
| Smartphone ownership | Binary                   | Tech access for routing app              |

#### Mobility-Specific Supplement Items (7-point Likert)

These bridge psychometrics → transport behavior and serve as face-validity checks:

1. "I prefer routes I already know, even if alternatives might be faster" _(familiarity preference — links to Conscientiousness, low Openness)_
2. "I would take a 5-minute longer route if it passes through a more pleasant environment" _(experiential value — links to Openness, Agreeableness)_
3. "I enjoy encountering people I know during my commute" _(social routing — links to Extraversion)_
4. "I feel uncomfortable using transport modes I haven't tried before" _(modal anxiety — links to Neuroticism, low Sensation Seeking)_
5. "I actively choose lower-carbon transport options when available" _(environmental priority — links to Moral Foundations: Care)_
6. "I'm willing to combine multiple transport modes in a single trip if it saves time" _(modal flexibility — links to Openness, low Conscientiousness)_
7. "I prefer well-lit, busy routes even if they take longer" _(safety preference — links to Neuroticism, gender interaction)_
8. "Bad weather significantly changes my transport choices" _(weather sensitivity — situational moderator)_

---

## 3. ANALYSIS PIPELINE

### 3.1 Software Stack

| Stage             | Tool                                                    | Purpose                                         |
| ----------------- | ------------------------------------------------------- | ----------------------------------------------- |
| Design generation | Ngene or R `idefix`                                     | D-optimal fractional factorial                  |
| Survey platform   | LimeSurvey (self-hosted) or Google Forms + custom logic | Data collection                                 |
| Data cleaning     | Python (pandas)                                         | Response quality filtering                      |
| Descriptive stats | Python (scipy.stats)                                    | Personality distribution, choice frequencies    |
| MNL estimation    | **Biogeme** (Python)                                    | Core choice model with personality interactions |
| Mixed Logit       | **Biogeme** or `pylogit`                                | Random parameter extension                      |
| Latent Class      | **Biogeme**                                             | Persona cluster discovery                       |
| Visualization     | matplotlib, seaborn, Plotly                             | Figures for thesis                              |

### 3.2 Biogeme Model Specification

```python
import biogeme.biogeme as bio
import biogeme.database as db
import biogeme.expressions as exp

# Load data
database = db.Database("survey_data", df)

# Define variables
TRAVEL_TIME = exp.Variable('travel_time')
MODE_SCOOTER = exp.Variable('mode_scooter')  # dummy coded
MODE_SHUTTLE = exp.Variable('mode_shuttle')   # dummy coded
ELEVATION = exp.Variable('elevation')
SCENERY = exp.Variable('scenery')
CROWDING = exp.Variable('crowding')
COVER = exp.Variable('cover')
LIGHTING = exp.Variable('lighting')

# Personality variables (person-level)
OPENNESS = exp.Variable('openness')
CONSCIENTIOUSNESS = exp.Variable('conscientiousness')
EXTRAVERSION = exp.Variable('extraversion')
AGREEABLENESS = exp.Variable('agreeableness')
NEUROTICISM = exp.Variable('neuroticism')
SENSATION_SEEKING = exp.Variable('sensation_seeking')

# Parameters to estimate
# Main effects
B_TIME = exp.Beta('B_TIME', 0, None, None, 0)
B_SCOOTER = exp.Beta('B_SCOOTER', 0, None, None, 0)
B_SHUTTLE = exp.Beta('B_SHUTTLE', 0, None, None, 0)
B_ELEVATION = exp.Beta('B_ELEVATION', 0, None, None, 0)
B_SCENERY = exp.Beta('B_SCENERY', 0, None, None, 0)
B_CROWDING = exp.Beta('B_CROWDING', 0, None, None, 0)
B_COVER = exp.Beta('B_COVER', 0, None, None, 0)
B_LIGHTING = exp.Beta('B_LIGHTING', 0, None, None, 0)

# Personality interaction coefficients (γ) — THE THESIS CORE
# Openness × Scenery
G_OPEN_SCENE = exp.Beta('G_OPEN_SCENE', 0, None, None, 0)
# Openness × Mode flexibility
G_OPEN_SCOOTER = exp.Beta('G_OPEN_SCOOTER', 0, None, None, 0)
# Neuroticism × Crowding
G_NEUR_CROWD = exp.Beta('G_NEUR_CROWD', 0, None, None, 0)
# Neuroticism × Lighting
G_NEUR_LIGHT = exp.Beta('G_NEUR_LIGHT', 0, None, None, 0)
# Neuroticism × Cover
G_NEUR_COVER = exp.Beta('G_NEUR_COVER', 0, None, None, 0)
# Extraversion × Crowding (opposite direction from Neuroticism)
G_EXTR_CROWD = exp.Beta('G_EXTR_CROWD', 0, None, None, 0)
# Sensation Seeking × Elevation (thrill of steep routes)
G_SS_ELEV = exp.Beta('G_SS_ELEV', 0, None, None, 0)
# Sensation Seeking × Scooter mode
G_SS_SCOOTER = exp.Beta('G_SS_SCOOTER', 0, None, None, 0)
# Conscientiousness × Time (stronger time sensitivity)
G_CONS_TIME = exp.Beta('G_CONS_TIME', 0, None, None, 0)

# Utility functions with personality-parameterized β
V1 = (B_TIME + G_CONS_TIME * CONSCIENTIOUSNESS) * TRAVEL_TIME_1 + \
     (B_SCENERY + G_OPEN_SCENE * OPENNESS) * SCENERY_1 + \
     (B_CROWDING + G_NEUR_CROWD * NEUROTICISM + G_EXTR_CROWD * EXTRAVERSION) * CROWDING_1 + \
     (B_ELEVATION + G_SS_ELEV * SENSATION_SEEKING) * ELEVATION_1 + \
     (B_SCOOTER + G_OPEN_SCOOTER * OPENNESS + G_SS_SCOOTER * SENSATION_SEEKING) * MODE_SCOOTER_1 + \
     (B_COVER + G_NEUR_COVER * NEUROTICISM) * COVER_1 + \
     (B_LIGHTING + G_NEUR_LIGHT * NEUROTICISM) * LIGHTING_1

# ... V2, V3 analogous

# MNL model
logprob = exp.log(exp.bioLogit(V1, {1: V1, 2: V2, 3: V3}, CHOICE))

# Estimate
biogeme_model = bio.BIOGEME(database, logprob)
results = biogeme_model.estimate()
```

### 3.3 Hypothesis Testing Matrix

| Hypothesis                                         | γ Coefficient  | Expected Sign     | Literature Basis                   |
| -------------------------------------------------- | -------------- | ----------------- | ---------------------------------- |
| High Openness → prefer scenic routes               | G_OPEN_SCENE   | +                 | Ory & Mokhtarian (2005)            |
| High Openness → more willing to try scooter        | G_OPEN_SCOOTER | +                 | Anable (2005) attitudinal segments |
| High Neuroticism → avoid crowded routes            | G_NEUR_CROWD   | -                 | Personality-stress literature      |
| High Neuroticism → prefer covered routes           | G_NEUR_COVER   | +                 | Weather exposure as stressor       |
| High Neuroticism → prefer well-lit routes          | G_NEUR_LIGHT   | +                 | Safety-seeking behavior            |
| High Extraversion → prefer crowded routes          | G_EXTR_CROWD   | +                 | Social stimulation seeking         |
| High Sensation Seeking → accept steep routes       | G_SS_ELEV      | +                 | Jonah (1997) 40-study meta         |
| High Sensation Seeking → prefer scooter            | G_SS_SCOOTER   | +                 | Burtăverde (2018) vehicle risk     |
| High Conscientiousness → stronger time sensitivity | G_CONS_TIME    | - (more negative) | Planning/punctuality trait         |

### 3.4 Model Comparison Strategy

Estimate in sequence, compare with likelihood ratio tests and AIC/BIC:

```
Model 0: MNL with main effects only (no personality)
    → Baseline: βₖ only

Model 1: MNL with personality interactions
    → βₖₙ = βₖ₀ + Σⱼ γₖⱼ · Ψⱼₙ
    → LR test vs Model 0: does personality improve fit?

Model 2: Mixed Logit with personality interactions
    → βₖₙ ~ Normal(βₖ₀ + Σⱼ γₖⱼ · Ψⱼₙ, σₖ²)
    → Captures residual heterogeneity

Model 3: Latent Class with personality as class predictors
    → Discovers emergent persona clusters from choice data
    → Compare with a priori HyperPersona clusters

Model 4 (if data permits): Hybrid Choice Model
    → Integrates latent psychometric constructs directly into choice model
    → Accounts for measurement error in personality scores
```

**The key thesis result:** If Model 1 significantly outperforms Model 0 (LR test, p < 0.05), personality predicts route choice. If Model 2 outperforms Model 1, there's additional unobserved heterogeneity. If Model 3 reveals clusters that align with HyperPersona archetypes, your schema is empirically validated.

---

## 4. SURVEY ADMINISTRATION

### 4.1 Platform Recommendation

**LimeSurvey (self-hosted on Turkish server)** — best for KVKK compliance

- Open source, install on a Turkish VPS (Hetzner Türkiye or local provider)
- Native randomization, branching logic, forced-response
- Export to CSV for Biogeme/Python
- Full control over data residency

**Alternative: Qualtrics** (if university has license)

- Better UX for complex DCE layouts
- Built-in conjoint/DCE module
- Limitation: data stored on EU/US servers (KVKK cross-border issue)

### 4.2 Quality Controls

1. **Attention checks:** 2 items embedded in psychometric battery
   - "Please select 'Strongly Disagree' for this item"
   - Flag respondents who fail both
2. **Completion time filter:** Remove responses < 5 min (impossibly fast) or > 60 min (distracted)
3. **Dominance check:** Include 1 choice set where one alternative strictly dominates (faster, nicer, less crowded, etc.). Respondents who don't choose the dominant option may be responding randomly.
4. **Straightlining detection:** Flag respondents who choose the same column (Route 1/2/3) for >80% of choice sets
5. **Test-retest:** Repeat 1 choice set (sets 3 and 11) to measure choice consistency

### 4.3 Pilot Study Protocol

**N = 30-50 (before main study)**

Purpose:

- Verify completion time (target: 25-35 min total)
- Check for attribute levels that are never chosen (dominated) or always chosen (dominated)
- Estimate preliminary β coefficients for Bayesian D-optimal redesign
- Test instrument comprehension (debrief 5 respondents)
- Calculate Cronbach's α for psychometric battery subscales

Pilot → Adjust attribute levels if needed → Update D-optimal design with pilot priors → Main study

---

## 5. INTEGRATION WITH SIMULATION

### 5.1 Survey → Simulation Pipeline

The estimated γ coefficients from the MNL become the calibration parameters for the simulation's persona-weighted cost function:

```
SURVEY DATA                    SIMULATION
───────────                    ──────────
Ψⱼₙ (personality scores)  →   Agent persona vectors
Xₖᵢ (route attributes)    →   Edge attributes in campus graph
γₖⱼ (estimated from MNL)  →   Persona-weight coefficients in cost function
βₖ₀ (baseline weights)    →   Default edge costs
σₖ² (from Mixed Logit)    →   Random perturbation on agent decisions
```

### 5.2 Closing the Loop

```
Phase 1: Simulation with ASSUMED weights (from literature)
Phase 2: Survey → MNL estimation → EMPIRICAL γ coefficients
Phase 3: Re-run simulation with empirical weights
Phase 4: Compare assumed vs. empirical simulation outputs
    → This comparison itself is a thesis finding
```

### 5.3 From γ to Persona-Weighted Cost Function

The existing cost function from the Execution Architecture:

```
C(route) = Σₖ wₖ · attribute_k(route)
```

Now becomes empirically grounded:

```
C(route, person_n) = Σₖ (βₖ₀ + Σⱼ γₖⱼ · Ψⱼₙ) · Xₖ(route)
```

Where every coefficient comes from data, not assumption.

---

## 6. VARIABLE REFERENCE TABLE

| Symbol   | Name                                | Source               | Type                  |
| -------- | ----------------------------------- | -------------------- | --------------------- |
| U_in     | Total utility                       | Computed             | Continuous            |
| V_in     | Systematic utility                  | Computed             | Continuous            |
| ε_in     | Random error                        | Assumed Gumbel       | Stochastic            |
| X₁...X₇  | Route attributes                    | DCE design           | Vary by attribute     |
| β₁...β₇  | Attribute weights                   | MNL estimation       | Continuous            |
| Ψ₁...Ψⱼ  | Personality dimensions              | Psychometric battery | Continuous (z-scored) |
| γₖⱼ      | Personality × attribute interaction | **PRIMARY OUTPUT**   | Continuous            |
| σₖ²      | Residual heterogeneity              | Mixed Logit          | Continuous            |
| P(i\|C)ₙ | Choice probability                  | MNL formula          | [0,1]                 |
| N        | Sample size                         | Target: 200-300      | Count                 |
| S        | Choice sets per person              | 12 (6 per block)     | Count                 |
| A        | Alternatives per set                | 3 + "none"           | Count                 |
| K        | Number of attributes                | 7                    | Count                 |
| J        | Number of personality dims          | 5-24 (tiered)        | Count                 |

---

## 7. KEY REFERENCES

- **Biogeme documentation:** https://biogeme.epfl.ch/
- **Ngene:** http://www.choice-metrics.com/
- **R idefix package:** https://cran.r-project.org/package=idefix
- **pylogit:** https://github.com/timothyb0912/pylogit
- **Ben-Akiva & Lerman (1985):** Discrete Choice Analysis — foundational textbook
- **Train (2009):** Discrete Choice Methods with Simulation — Mixed Logit bible
- **Hensher, Rose & Greene (2015):** Applied Choice Analysis — practical DCE design guide
- **Orme (2010):** Getting Started with Conjoint Analysis — sample size rules
- **Atak (2013):** TIPI Turkish validation
- **Cemalcilar et al. (2021):** BFI-2 Turkish validation
- **Jonah (1997):** Sensation seeking and risky driving meta-analysis
- **Ory & Mokhtarian (2005):** Liking for travel and personality
- **Prato (2009):** Route choice modeling review

---

## 8. CHECKLIST FOR IMPLEMENTATION

```
DESIGN PHASE
[ ] Select psychometric battery tier (minimum/recommended/full)
[ ] Generate D-optimal DCE design (Ngene or R idefix)
[ ] Create choice set visual cards (7 attributes × 3 levels × 3 alts)
[ ] Include dominance check set and repeated set
[ ] Add 2 attention check items to psychometric block
[ ] Build survey on LimeSurvey (Turkish-hosted server)
[ ] KVKK consent form: separate consents for personality data + choice data
[ ] Ethics board (Etik Kurul) submission

PILOT PHASE
[ ] Recruit N=30-50 pilot respondents
[ ] Measure completion time, dropout rate
[ ] Check for dominated attribute levels
[ ] Estimate preliminary β for Bayesian D-optimal redesign
[ ] Calculate Cronbach's α for all subscales
[ ] Debrief 5 respondents on comprehension

MAIN STUDY
[ ] Recruit N=200-300 (stratify by department if possible)
[ ] Administer survey with quality controls active
[ ] Apply response filters (time, attention, straightlining)
[ ] Export clean dataset

ANALYSIS PHASE
[ ] Estimate Model 0 (MNL, main effects only)
[ ] Estimate Model 1 (MNL + personality interactions)
[ ] LR test: Model 1 vs Model 0
[ ] Estimate Model 2 (Mixed Logit + personality)
[ ] Estimate Model 3 (Latent Class)
[ ] Extract γ coefficients → inject into simulation cost function
[ ] Re-run simulation with empirical weights
[ ] Compare assumed vs. empirical simulation outputs
```
