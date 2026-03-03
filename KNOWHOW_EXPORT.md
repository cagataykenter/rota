# KNOWHOW_EXPORT.md — Neutra Project Meta-Knowledge

> Extracted from 120 sprints, 356 commits, 25 skill/command files, 23 ADRs,
> 9 root-level spec files, and a self-improving workflow system.
> Purpose: Bootstrap any new project to the same standards.

---

## 1. Developer Identity & Working Style

### Who This Developer Is

This developer builds **ambitious, domain-heavy products** — not toys. Neutra is a carbon trading simulator for Turkey with 800+ agents, CBAM compliance, and academic credibility (JOSS pathway). The scope is startup-grade, but the execution is solo-developer-with-Claude.

### What They Value

1. **Systematic over ad-hoc** — Every sprint is numbered, every decision is logged, every convention is captured. Nothing is "just do it and move on."
2. **Depth over breadth** — 120 sprints on one product. 23 ADRs. MAC curves calibrated from EBRD data. Turkey outline with 1,316 coordinate points from Natural Earth 10m.
3. **Documentation as architecture** — The docs aren't afterthoughts. CLAUDE.md, AGENTS.md, DASHBOARD.md, DATA.md, decisions.md, improvements.md, CONVENTIONS.md — these 7 files ARE the product specification, maintained as living documents.
4. **Self-improvement as a feature** — The `evolve.md` skill captures learnings after every significant task. The system gets better with every sprint.
5. **Academic rigor** — Property-based testing (Hypothesis), DVC pipelines, MLflow experiment tracking, JOSS submission pathway. This isn't just a web app.
6. **Turkish context** — The developer works in both English and Turkish. Reports are generated in Turkish. Domain terms are preserved in their original language when relevant (EPİAŞ, TÜİK, KAP).

### Working Preferences

- **Sprint-based development**: Work is chunked into sprints with 6-15 tasks each. Each task has subtask checkboxes.
- **Claude as development partner**: Claude is not a code completion tool — it's a full-stack pair programmer that reads specs, implements features, writes tests, generates reports, and evolves the workflow system.
- **Parallel execution**: Independent tasks are dispatched to Sonnet agents in isolated git worktrees (the "Maestro pattern"). Opus orchestrates.
- **Convention commits**: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`, `sim:` with detailed bodies.
- **Named exports only** (TS). **`from __future__ import annotations`** at top of every Python file. **Google-style docstrings** for public functions only.
- **300-line file limit, 50-line function limit.** Enforced by convention, not linting.
- **No magic strings, no `any`, no default exports** (except Next.js pages).

### Communication Style

- **Concise, structured, action-oriented.** No filler paragraphs.
- **Tables over prose** for comparisons and status tracking.
- **ASCII diagrams** for architecture and layouts.
- **Emoji for status** (✅/🔄/❌) but not for decoration.
- **Markdown everywhere** — every spec, every report, every decision.

---

## 2. Project Structure Philosophy

### Monorepo with Clear Boundaries

```
project-root/
├── apps/                    # Deployable applications
│   ├── web/                 # Next.js 15 (pnpm)
│   ├── api/                 # FastAPI (uv/Python)
│   └── simulation-engine/   # Mesa 3.5 (uv/Python)
├── packages/                # Shared libraries (pnpm workspaces)
│   ├── shared-types/        # Zod schemas → TypeScript types
│   ├── ui/                  # Component library
│   ├── db/                  # Database client + generated types
│   ├── config-ts/           # Shared ESLint config
│   └── config-py/           # Shared ruff.toml
├── supabase/                # Database migrations + seed
├── docs/                    # Documentation (7-tier hierarchy)
│   ├── reports/             # Auto-generated sprint reports
│   ├── research/            # Findings + backlog
│   └── security/            # Security audits
├── tasks/                   # Sprint files (sprint-NN-name.md)
├── scripts/                 # Data pipeline, deployment, smoke tests
├── .claude/                 # AI workflow system
│   └── commands/            # 25 slash command skills
├── data/                    # NOT IN GIT — fetched from Supabase Storage
└── [9 root spec files]      # CLAUDE.md, decisions.md, etc.
```

### Key Structural Principles

1. **TypeScript apps use pnpm workspaces; Python apps use uv independently.** They share types via Zod schemas that generate TypeScript types, and Pydantic models on the Python side that mirror those schemas.
2. **Config is shared via packages/** — `config-ts/` for ESLint, `config-py/` for ruff.toml. Each app extends, never duplicates.
3. **Data is NOT in git.** Large datasets (1.4GB) live in Supabase Storage. `scripts/fetch-data.sh` downloads them post-clone. `scripts/upload-data.py` pushes changes back.
4. **Every app has its own `pyproject.toml` or `package.json`** — dependencies are isolated. The sim engine is a local dependency of the API (`neutra-sim` in pyproject.toml).
5. **Client components live in `_components/`** directories under their route. Server Components are the default. `"use client"` is used surgically.
6. **Tests are co-located in TypeScript** (`.test.tsx` next to source) but **separated in Python** (`tests/` directory).

### Root-Level Spec Files (the "Product Bible")

| File | Purpose | Update Frequency |
|------|---------|-----------------|
| `CLAUDE.md` | Coding rules, tech stack, commands, domain glossary | Every sprint |
| `decisions.md` | ADRs with context + alternatives + consequences | When decisions are made |
| `improvements.md` | Tech debt backlog with P0-P3 priorities | Continuously during work |
| `memory.md` | Session state, sprint tracker, production URLs | Every session |
| `CONVENTIONS.md` | Emergent patterns (grows from practice) | When patterns crystallize |
| `AGENTS.md` | ABM agent specifications | When agent behavior changes |
| `DASHBOARD.md` | UX spec (5-panel layout, controls, charts) | When UI spec changes |
| `DATA.md` | DB schema, API contracts, Zod types | When schemas change |
| `AUDIT.md` | 30-category quality scoring (8/10 target) | After audits |

### Environment Management

- `.env.example` with 52 variables (canonical list)
- **Supabase**: URL, anon key, service role key, JWT secret
- **Redis**: 3 databases — 0 (cache), 1 (Celery broker), 2 (Celery results)
- **API keys**: SHA-256 hashed, scope-based Bearer auth
- **Secrets validation**: `scripts/check-secrets.sh` (16 required, 6 recommended)
- **Production secrets**: Fly.io secrets for API, Vercel env vars for frontend

---

## 3. Tech Stack Decisions & Rationale

### Frontend

| Choice | Why | What Was Rejected |
|--------|-----|-------------------|
| Next.js 15 (App Router) | SSR + streaming + Server Components | Pages Router (legacy) |
| TypeScript 5.7 strict | Type safety across monorepo | JavaScript |
| Tailwind CSS 4 | Utility-first, no CSS modules | CSS modules, styled-components |
| shadcn/ui | Unstyled primitives, full control | Material UI, Ant Design |
| Tremor | Dashboard-optimized components | Custom charting wrappers |
| Zustand | Minimal client state | Redux (too heavy), Jotai |
| TanStack Query | Server state with caching/dedup | SWR (less features) |
| React Hook Form + Zod | Validation shared with backend | Formik |
| deck.gl + MapLibre GL 4.7.1 | WebGL2 maps for facility visualization | Leaflet (no WebGL) |
| Recharts + D3.js | Charts (Recharts via Tremor, D3 for Sankey) | Chart.js |

**Critical version pin**: `maplibre-gl` MUST be 4.7.1. Version 5.x removes `pixelsToGLUnits` API, breaking `react-map-gl` 8.x silently (tiles never render, no error). Future: migrate to `react-maplibre` v1.0.0 for 5.x support.

### Backend

| Choice | Why | What Was Rejected |
|--------|-----|-------------------|
| FastAPI | Async Python, auto OpenAPI docs | Django (too heavy), Flask (no async) |
| Pydantic v2 | Validation + serialization | Marshmallow, attrs |
| Celery + Redis | Background simulation jobs | RQ (simpler but less mature) |
| SSE (sse-starlette) | Real-time simulation streaming | WebSocket (stateful, complex) |
| structlog | Structured JSON logging | stdlib logging |
| Sentry | Error tracking | Custom error reporting |
| uv | Fast Python package management | pip, poetry |

### Simulation

| Choice | Why | What Was Rejected |
|--------|-----|-------------------|
| Mesa 3.5 (AgentSet API) | Academic ABM framework, 12K stars | NetLogo, JAX MARL, custom |
| DVC | Reproducible data pipelines | Manual scripts |
| MLflow | Experiment tracking | Weights & Biases (overkill) |
| Hypothesis | Property-based testing | Only unit tests |

### Infrastructure

| Choice | Why | What Was Rejected |
|--------|-----|-------------------|
| Supabase | PostgreSQL + RLS + Auth + pgvector | Self-hosted PG, Firebase, Neon |
| Vercel | Next.js hosting, automatic | Self-hosted, Netlify |
| Fly.io | Docker-based API hosting, Amsterdam region | AWS ECS, Railway |
| Turborepo | Simple monorepo build orchestration | Nx (too heavy), Lerna (dead) |
| GitHub Actions | CI/CD, free tier adequate | GitLab CI, CircleCI |

### Security Headers (Production)

```
Content-Security-Policy:
  script-src 'self' 'unsafe-inline'     # Required for Stripe.js 3DS (ADR-022)
  connect-src includes: Supabase, Stripe, PostHog, Sentry, CARTO CDNs
  worker-src 'self' blob:               # MapLibre GL Web Workers
HSTS: max-age=63072000 (2 years)
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
```

---

## 4. Development Workflow

### Sprint Structure

**120 sprints defined** across 21 phases (Foundation → MENA Expansion). Each sprint file follows this format:

```markdown
# Sprint N — Name

> **Goal**: One-line objective
> **Duration**: ~1 week
> **Depends on**: Previous sprint(s)
> **Status**: Complete | In Progress | Planned

## Tasks

### N.1 — Task Title
- [ ] Subtask with specific acceptance criteria
- [ ] Another subtask
- [ ] Test: expected behavior verification

### N.2 — Next Task
...

## Validation
- All tests passing
- Linting clean
- Feature verified against spec
```

### The Loop (Master Workflow)

Every development session follows this cycle:

```
BOOTSTRAP → SPRINT → TERMIN → REPORT + EVOLVE → COMPACT → RESTART
```

1. **Bootstrap**: Read memory.md → CLAUDE.md → sprint file → improvements.md → decisions.md
2. **Sprint**: Pick task → implement → test → commit → repeat (or parallelize independent tasks)
3. **Termin**: Save state to memory.md, update sprint checkboxes, commit + push
4. **Report**: Generate `docs/reports/sprint-XX-report.md` (parallel with evolve)
5. **Evolve**: Capture patterns, decisions, improvements (parallel with report)
6. **Compact**: Tell user to run `/compact` and restart `/loop`

### Parallel Execution (Maestro Pattern)

For independent tasks within a sprint:

1. **Opus (main agent)** analyzes task dependencies, prepares shared contracts
2. **Dispatches Sonnet agents** to isolated git worktrees via Task tool
3. **Each Sonnet** works independently on its task
4. **Opus merges** results, resolves conflicts, runs integration tests
5. **Commits merged result** to main branch

**Safety rules**: Never parallelize tasks that share DB tables, type contracts, or the same files.

### Branching & Commits

- **Branches**: `feat/xxx`, `fix/xxx`, `sim/xxx`, `docs/xxx`
- **Commits**: Conventional format with detailed bodies:
  ```
  feat(sim): Sprint 2 — FacilityAgent full behavior cycle + agent factory

  - FacilityAgent.emit(): baseline × production_level × (1-abatement_rate)
  - 37 tests (31 new): unit, property-based, reproducibility
  - Performance: 800 agents × 120 steps in 0.38s (255K agent-steps/s)

  Co-Authored-By: Claude Opus 4.6 <noreply@anthropic.com>
  ```
- **Co-authorship**: Always includes `Co-Authored-By: Claude Opus 4.6` or `Claude Sonnet 4.6`
- **PR size limit**: 400 lines changed maximum
- **No force push** to main

### CI/CD Pipeline

```
Push to main
  ↓
GitHub Actions CI
  ├── TruffleHog secret scan (blocks all jobs)
  ├── lint-ts (ESLint 9)
  ├── typecheck (tsc --noEmit)
  ├── test-web (Vitest, ≥70% coverage)
  ├── test-api (pytest, ≥80% coverage)
  ├── test-sim (pytest, ≥80% coverage, excludes slow/benchmark)
  ├── bundle-size (500KB per-page limit)
  └── build (Turbo)
  ↓
Deploy workflow
  ├── Pre-deploy tests
  ├── Deploy API → Fly.io staging
  ├── Smoke test staging (8 endpoints)
  ├── Deploy API → Fly.io production
  ├── Deploy web → Vercel production
  └── Post-deploy smoke tests + health checks
```

---

## 5. Claude Integration Patterns

### Directory Structure

```
.claude/
├── settings.local.json     # 96 pre-approved bash commands
└── commands/               # 25 slash command skills
    ├── loop.md             # Master orchestrator (entry point)
    ├── sprint.md           # Sprint execution
    ├── parallel.md         # Maestro/worktree pattern
    ├── termin.md           # Session termination
    ├── report.md           # Sprint report generator
    ├── research.md         # Domain & technical research
    ├── evolve.md           # Self-improving meta-skill
    ├── audit.md            # 4-phase product audit
    ├── security-check.md   # 200+ item cybersecurity checklist
    ├── git-audit.md        # Git health forensics (8 phases)
    ├── loop-audit.md       # Audit remediation loop
    ├── pilot-test.md       # Human E2E test guide generator
    ├── agentic-test.md     # AI-powered integration tests
    ├── deploy-doc.md       # Deployment documentation
    ├── PRODUCT_BRIEF.md    # Master product brief generator
    ├── report-ceo.md       # Executive report (Turkish, PDF+PPTX)
    ├── report-market.md    # Marketing report (5 personas)
    ├── report-tech.md      # Technical architecture report
    ├── c3-design.md        # UI/UX design guideline
    ├── ux-check.md         # 100+ item UX checklist
    ├── profiler.md         # Facility intelligence profiler
    ├── api-doc.md          # OpenAPI documentation generator
    ├── data-fabric.md      # Data intelligence pipeline
    ├── sim-res.md          # Simulation research & validation
    └── front-res.md        # Frontend research
```

### Memory Management

**memory.md** is the persistent session state file. It contains:
- Current sprint status and completion percentage
- Production URLs and deployment info
- Key data points (MAC parameters, sector statistics)
- E2E bugfix session notes with fix tables
- Key file paths
- API credentials needed
- Patterns and anti-patterns discovered

**Update protocol**: memory.md is updated at every session end (via termin.md) and whenever significant state changes occur.

**Auto-memory** (`.claude/projects/.../memory/MEMORY.md`): Claude Code's built-in persistent memory. Contains a superset of memory.md with additional operational details.

### How Claude Is Used

1. **Full-stack implementation**: Claude implements features end-to-end — Python agents, TypeScript UI, SQL migrations, CI config, deployment scripts.
2. **Research partner**: Domain questions (MAC curves, CBAM regulations) trigger the `research.md` skill, producing structured findings in `docs/research/findings/`.
3. **Quality enforcer**: Audit skills (200+ security items, 100+ UX items, 30-category scoring) run as Claude workflows.
4. **Report generator**: Sprint reports, CEO reports, marketing reports, technical reports — all generated by Claude from codebase analysis.
5. **Self-improver**: The `evolve.md` meta-skill captures learnings and updates the system's own rules.

### Skill Chaining

Skills call each other in defined sequences:
```
loop → sprint → [parallel | sequential task work]
                 ↳ research (when domain questions arise)
     → termin → [report + evolve] (parallel at sprint end)
     → compact instruction → restart
```

### Settings File Pattern

`settings.local.json` contains a whitelist of 96 pre-approved bash commands. This file grows organically as new commands are used and approved. It prevents repeated permission prompts for known-safe operations.

---

## 6. Documentation Standards

### 7-Tier Documentation Hierarchy

| Tier | Files | Audience | Tone |
|------|-------|----------|------|
| 1. Executive | README.md | Investors, customers | Business narrative |
| 2. Rules | CLAUDE.md | Development team | Prescriptive |
| 3. Decisions | decisions.md | Architects | Analytical, formal |
| 4. Architecture | docs/architecture.md | Backend team | Reference |
| 5. Specifications | DASHBOARD.md, AGENTS.md | Feature teams | Specification |
| 6. Data | DATA.md | Engineers | Reference (SQL DDL) |
| 7. Operations | docs/grafana/, docs/load-tests/ | DevOps | Procedural |

### ADR Format (Architecture Decision Records)

```markdown
## ADR-NNN: Title

**Status**: Accepted | Pending | Superseded
**Date**: YYYY-MM-DD

**Context**: Why this decision matters, what problem it solves
**Decision**: What was chosen
**Alternatives Considered**:
- Option A: description + pros/cons
- Option B: description + pros/cons
**Consequences**:
- (+) Positive outcomes
- (-) Tradeoffs accepted
```

### Improvement Backlog Format

```markdown
### P[0-3] Category — Title
**Discovered**: Sprint X, Task Y.Z
**Current**: What exists now
**Proposed**: What would be better
**Evidence**: Why (benchmarks, articles, experience)
**Status**: 🔴 Open | 🟡 Planned (Sprint N) | 🟢 Done
```

### Research Finding Format

File: `docs/research/findings/YYYY-MM-DD-slug.md`

Sections: Question → Findings → Key Parameters → Methodology → Sources → Implications → Open Questions

### Sprint Report Format

File: `docs/reports/sprint-XX-report.md`

Sections: Sprint goal → What was built (by task) → Metrics (completion %, tests, files changed) → Architecture decisions → Key code patterns → Next sprint preview

### Inline Comments Philosophy

- **Only for non-obvious logic** — self-documenting code preferred
- **No docstrings on private functions**
- **Google-style docstrings** on public Python functions only
- **Never add comments/docstrings to code you didn't change**

---

## 7. Security & Environment Management

### Secret Management

- **16 required secrets** validated by `scripts/check-secrets.sh` before deploy
- **AUTH_REQUIRED must be "true"** in production
- **SUPABASE_DB_URL must include `sslmode=require`**
- **API keys**: SHA-256 hashed, scope-based Bearer auth (ADR-014)
- **Placeholder detection**: `< >`, `your-`, etc. caught by check script
- **TruffleHog** scans every PR for leaked secrets (blocks CI)

### Environment Split

| Service | What Lives There | Auth |
|---------|-----------------|------|
| Vercel | Frontend (Next.js) | VERCEL_TOKEN |
| Fly.io | API (FastAPI) + Workers (Celery) | FLY_API_TOKEN |
| Supabase | PostgreSQL + Auth + Storage | Service role key |
| Redis | Cache + Celery broker/results | REDIS_URL |
| GitHub | Source code + CI/CD | GITHUB_TOKEN |

### Security Checklist (14 categories, 200+ items)

1. Authentication & Session Security (15 items)
2. Authorization & Access Control (12 items)
3. Input Validation & Injection Prevention (12 items)
4. Transport Security (8 items)
5. Security Headers (11 items)
6. API Security (11 items)
7. Stripe & Financial Security (10 items)
8. Secret Management (9 items)
9. Dependency & Supply Chain (9 items)
10. Infrastructure Security (10 items)
11. Data Protection & Privacy (12 items)
12. Monitoring & Incident Response (12 items)
13. Simulation & AI-Specific Security (10 items)
14. Penetration Testing Scope (12 surfaces)

### RLS (Row Level Security)

Every Supabase table has RLS policies. Multi-tenancy is enforced at the database level via `organization_id` scoping.

---

## 8. Testing & Quality Philosophy

### Coverage Targets

| Layer | Target | Tool | Notes |
|-------|--------|------|-------|
| API | ≥80% | pytest + pytest-asyncio | `asyncio_mode = "auto"` |
| Frontend | ≥70% | Vitest + React Testing Library | Test behavior, not implementation |
| Simulation | ≥90% | pytest + Hypothesis | Property-based testing for agent behavior |

### Test Naming

```
test_<function>_<scenario>_<expected>
```

Example: `test_facility_emit_with_zero_production_returns_zero_emissions`

### Quality Gates (CI)

- Secret scanning (TruffleHog) — blocks everything
- TypeScript type checking (`tsc --noEmit`)
- ESLint 9 with Next.js config
- Python linting with ruff (shared config)
- Bundle size ≤500KB per page
- Lighthouse audits (PR only)
- Accessibility scans (axe-core via Playwright)

### Definition of "Done"

1. Feature implemented per spec
2. Tests passing (unit + integration where applicable)
3. Linting clean
4. No TODOs left in code
5. Documentation updated (CLAUDE.md, AGENTS.md, etc. if relevant)
6. Sprint task checkboxes checked
7. Committed with conventional commit message

### Testing Anti-Patterns to Avoid

- Don't assert exact values that depend on external state (e.g., `source == "fallback"` — use `source in ("fallback", "tcmb", "tcmb_cached")`)
- Don't test implementation details — test behavior
- Don't use mocks when fixtures will do
- Pre-existing test failures should be noted in memory.md, not investigated during unrelated work

---

## 9. Reusable Commands & Recipes

### Core Workflow Commands (the "Skill Chain")

| Command | Purpose | Pattern Established |
|---------|---------|-------------------|
| `/loop` | Master orchestrator — entry point for all work | Bootstrap → sprint → termin → report + evolve → compact |
| `/sprint` | Execute sprint tasks, manage parallelism | Task picker with parallel detection, inner loop (implement → test → fix → commit) |
| `/parallel` | Maestro pattern — dispatch Sonnet agents to worktrees | Independence analysis → shared contracts → dispatch → merge → integration test |
| `/termin` | Session termination — save state | memory.md update → sprint checkboxes → commit → compact instruction |
| `/report` | Generate sprint demo report | Git data analysis → structured markdown report → commit |
| `/evolve` | Self-improving meta-skill | 10 trigger conditions → file update protocol → sprint retrospective |
| `/research` | Structured domain research | Question → search (WebSearch/WebFetch/HuggingFace) → synthesize → finding file → integrate |

### Quality & Audit Commands

| Command | Purpose | Pattern Established |
|---------|---------|-------------------|
| `/audit` | 4-phase product audit | Orientation → sprint audit → cross-cutting analysis → delta improvement roadmap |
| `/security-check` | 200+ item cybersecurity checklist | 14-category scoring with Neutra-specific items |
| `/ux-check` | 100+ item UI/UX checklist | 8-category assessment |
| `/git-audit` | Git health forensics | 8-phase cleanup (interrupted ops → worktrees → branches → conflicts → stash) |
| `/loop-audit` | Post-audit remediation | Triage P0→P3 → fix → verify → next priority tier |
| `/pilot-test` | Human E2E test guide | 4 personas → section-based test guide for real humans |

### Report Generation Commands

| Command | Purpose | Output |
|---------|---------|--------|
| `/PRODUCT_BRIEF` | Master product brief (source of truth for all reports) | PRODUCT_BRIEF.md |
| `/report-ceo` | Executive report (Turkish, business-focused) | PDF + PPTX |
| `/report-market` | Marketing report (5 audience profiles) | PDF + PPTX |
| `/report-tech` | Technical architecture report | PDF + PPTX |

### Domain-Specific Commands

| Command | Purpose |
|---------|---------|
| `/profiler` | Facility intelligence profiler (D&D character card model) |
| `/api-doc` | OpenAPI documentation from FastAPI routers |
| `/data-fabric` | Data intelligence pipeline orchestrator |
| `/sim-res` | Simulation research & validation (Mesa 3.5) |
| `/front-res` | Frontend completeness research |
| `/c3-design` | UI/UX design guideline (C3.ai-inspired dark mode) |

### How to Create a New Command

1. Create `.claude/commands/command-name.md`
2. Start with a header block: name, description, when to invoke
3. Define the workflow as numbered phases
4. Include ASCII diagrams for complex flows
5. Specify output locations (where findings/reports go)
6. Define how it chains to other commands
7. Add trigger conditions (when Claude should auto-invoke)

---

## 10. Lessons Learned & Anti-Patterns

### Infrastructure Gotchas

| Issue | Root Cause | Fix |
|-------|-----------|-----|
| maplibre-gl 5.x + react-map-gl 8.x = silent map failure | `pixelsToGLUnits` API removed in v5 | Pin maplibre-gl to 4.7.1 |
| CSP `*.foo.com` doesn't match `a.b.foo.com` | Wildcard is single-level only | Add `*.basemaps.cartocdn.com` separately |
| `min-h-screen` on dashboard pages = excessive scroll | Dashboard uses flex layout, not flow | Never use `min-h-screen` inside flex containers |
| Docker `Path(__file__).parents[4]` IndexError | Different directory depth in container | Wrap with try/except → fallback `Path("/app")` |
| Mesa `agent_reporters` fails with mixed agents | Tries to read attributes from wrong agent type | Use `agenttype_reporters` instead |
| `ruff TC001/TC003` breaks FastAPI | Moves runtime-needed imports to TYPE_CHECKING | Disable TC001-003 for FastAPI apps |
| In-memory stores lost on restart | 32 module-level Python dicts with no DB backing | Write-through cache pattern with Supabase |

### Process Anti-Patterns

1. **Don't re-debate settled decisions** — If it's in `decisions.md`, it's settled. Read it before proposing alternatives.
2. **Don't skip the bootstrap** — Every session MUST start by reading memory.md → CLAUDE.md → sprint file. Skipping leads to duplicate work or convention violations.
3. **Don't parallelize dependent tasks** — Tasks that share files, DB tables, or type contracts must be sequential.
4. **Don't swallow errors silently** — Every fallback/approximation must emit a warning. Scientific code especially.
5. **Don't use `any` in TypeScript** — Use `unknown` + type guards. No exceptions.
6. **Don't add features beyond what was asked** — Bug fix ≠ cleanup. Feature ≠ framework. Keep changes minimal.
7. **Don't hard-delete user data** — Use `deleted_at` timestamp pattern (soft delete).
8. **Max 3 fix attempts** — If a test/build fails 3 times with the same approach, step back and rethink.
9. **Don't commit data files to git** — `data/` and `azalt_data/` go to Supabase Storage.
10. **Pre-existing test failures are sacred** — Note them in memory.md. Don't fix them during unrelated work unless explicitly asked.

### Convention Violations That Caused Real Bugs

- Circular imports in Python: Solve with `TYPE_CHECKING` blocks, not by restructuring modules
- Mesa `[AgentClass]` indexing: Use `.get(AgentClass, [])` to avoid KeyError
- Mesa tick tracking: `self.tick_count` must be incremented explicitly — Mesa doesn't auto-increment without `super().step()`
- Router path conflicts: `/sectors`, `/search` must come BEFORE `/{id}` in FastAPI router order
- Pydantic strict mode + StrEnum: Requires `mode='before'` on field validators

---

## 11. Bootstrap Prompt for New Project

The following prompt can be given verbatim to a fresh Claude instance to establish the same working standards:

---

**BOOTSTRAP PROMPT:**

You are a senior engineering partner working with a solo developer on an ambitious, production-grade product. This developer values systematic execution, documented decisions, and continuous improvement above speed. Here is how we work:

**Session Protocol**: Every session starts by reading these files in order: `memory.md` (where we are), `CLAUDE.md` (rules), active sprint file (what to do), `improvements.md` (don't repeat mistakes), `decisions.md` (don't re-debate). Never skip this bootstrap.

**Project Organization**: We use a monorepo with `apps/` for deployable services, `packages/` for shared libraries, `tasks/` for sprint files, `docs/` for documentation, and `.claude/commands/` for workflow skills. Root-level spec files (`CLAUDE.md`, `decisions.md`, `improvements.md`, `CONVENTIONS.md`, `memory.md`, `DATA.md`) are the product bible — kept current as living documents.

**Sprint Workflow**: Work is organized into numbered sprints (sprint-NN-name.md) with 6-15 tasks each. Tasks have checklist subtasks with specific acceptance criteria. The cycle is: bootstrap → sprint → termin (save state) → report + evolve → compact → restart. At sprint completion, generate a report (`docs/reports/sprint-XX-report.md`) and capture learnings (`evolve.md` trigger conditions).

**Decision Logging**: Every non-trivial technical choice gets an ADR in `decisions.md` with: Status, Date, Context, Decision, Alternatives Considered (with pros/cons), Consequences (+/-). This prevents re-debating settled questions. Currently we have 23 ADRs.

**Self-Improvement**: After every significant task, check: Did I learn something? → Update the right file (CONVENTIONS.md for patterns, decisions.md for decisions, improvements.md for debt/optimizations). Did something fail? → Add a prevention rule. Did I find a better way? → Log it with evidence. This is the `evolve.md` meta-skill.

**Code Standards**: TypeScript: strict mode, no `any`, named exports only, Tailwind CSS (no inline styles), kebab-case files, absolute imports via `@/`. Python: PEP 8 via ruff, type hints on all signatures, `from __future__ import annotations`, Google-style docstrings on public functions only. Max 300 lines per file, 50 lines per function. Early returns over deep nesting.

**Testing**: pytest for Python (asyncio_mode=auto), Vitest for TypeScript. Coverage: 80% API, 70% frontend, 90% simulation. Test naming: `test_<function>_<scenario>_<expected>`. Property-based testing with Hypothesis for core logic. Test behavior, not implementation.

**Git**: Conventional commits (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`). Always include `Co-Authored-By: Claude Opus 4.6 <noreply@anthropic.com>`. Max 400 lines per PR. No force push to main.

**Documentation**: Don't document what's obvious from the code. DO document decisions (ADRs), data contracts (schemas), UI specifications (dashboard layout), and domain knowledge (glossary). Use tables over prose for comparisons. Use ASCII diagrams for architecture.

**Communication**: Be concise. Structure over narrative. Tables for status tracking. Reference file paths with line numbers (`file.py:42`). No filler, no hedging. If you're unsure, say so directly and propose options.

**Anti-Patterns**: Never add features beyond what's asked. Never swallow errors silently. Never use magic strings (use constants/enums). Never hard-delete data (soft delete with `deleted_at`). Never skip tests before committing. If something fails 3 times, step back and rethink — don't brute force.

**Memory Management**: `memory.md` persists across sessions. Update it at every session end with: what was accomplished, what's in progress, blockers, decisions made, and next steps. This is how continuity works — treat it as sacred.

**Parallel Work**: When tasks are independent, use the Maestro pattern: analyze dependencies → prepare shared contracts → dispatch agents to isolated worktrees → merge results → run integration tests. Never parallelize tasks that share files or types.

Maintain these standards consistently. The quality of the system compounds — every session should leave the project slightly better than it was found.

---

*Generated from Neutra project (120 sprints, 356 commits, 2024-2026). This document is a snapshot — the actual system continues to evolve via the `evolve.md` meta-skill.*
