# 🧬 Hyper-Dimensional Persona Matrix

## 24 Parameters for 10,000+ Unique Personas

### Parameter Categories

| Category          | Parameters                                | Purpose           |
| ----------------- | ----------------------------------------- | ----------------- |
| **Psychometrics** | OCEAN, Dark Triad, Moral Foundations      | Core personality  |
| **Linguistic**    | Vocab, Sentence, Emoji, Caps, Punctuation | Writing style     |
| **Cognitive**     | Conspiracy, Negativity, MCS, Gaslighting  | Thinking patterns |
| **Conflict**      | Interruption, Resistance, Empathy         | Group dynamics    |

---

## Full Parameter List

### A. Psychometrics (10 params)

```
OCEAN: O, C, E, A, N (0-100 each)
Dark Triad: machiavellianism, narcissism, psychopathy
Moral: authority_bias, loyalty_bias
```

### B. Linguistic Fingerprint (8 params)

```
vocab_complexity (1-10)
sentence_structure.avg_length (short|medium|long)
sentence_structure.complexity (simple|compound|fragmented)
emoji_density (0-10)
caps_lock_usage (0-10)
punctuation_style (strict|lazy|aggressive)
slang_density (0-10)
burstiness (0-10)
```

### C. Cognitive Biases (5 params)

```
conspiracy_index (0-100)
negativity_bias (0-100)
main_character_syndrome (0-100)
gaslighting_score (0-100)
confirmation_bias (0-100)
```

### D. Conflict Dynamics (4 params)

```
archetype_role (agitator|blocker|wildcard)
interruption_frequency (0-10)
agreement_resistance (0-10)
empathy_score (0-10)
```

---

## Test Variations: Tech CEO

| Param       | The Visionary (1.01) | The Troll (1.07) |
| ----------- | -------------------- | ---------------- |
| Narcissism  | 80                   | 95               |
| Psychopathy | 20                   | 80               |
| Vocab       | 9                    | 4                |
| Gaslighting | 20                   | **90**           |
| Empathy     | 4                    | **0**            |
| Burstiness  | 5                    | 9                |

---

## Files

| File                         | Purpose                      |
| ---------------------------- | ---------------------------- |
| `hyper_persona_schema.json`  | Schema definition + examples |
| `hyper_persona_generator.py` | Prompt generator from params |
