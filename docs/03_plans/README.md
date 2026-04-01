# 03 — Plans

> **Level:** Plans — *Step-by-step preparation and execution*

---

## Purpose

This document is the preparation checklist for the facilitator. Work through each phase in order. Every step has a verification check — if the check fails, don't proceed.

---

## Phase 1 — Environment Setup (Before the Workshop)

### 1.1 Clone and verify the repository

```bash
git clone <repo-url> nopcommerce-workshop
cd nopcommerce-workshop
git checkout workshop-base
```

**Verify:**
```bash
docker compose up -d
# Wait ~2 minutes for SQL Server + nopCommerce to initialise
curl -s -o /dev/null -w "%{http_code}" http://localhost:80
# Expected: 200
```

### 1.2 Install tooling

```bash
# .NET SDK (for running unit tests)
dotnet --version   # Expect 9.0+

# Node.js + Playwright (for E2E tests)
node --version     # Expect 20+
npm install
npx playwright install --with-deps chromium
```

### 1.3 Verify agent tooling

```bash
# Claude Code (or whichever agent tooling you're using)
claude --version

# Confirm AGENTS.md / CLAUDE.md is present in repo root
cat CLAUDE.md
```

**Verify:** Agent can be launched in the repo directory and responds to queries about the codebase.

### 1.4 Prepare all branches

Create all workshop branches from `workshop-base` so you can switch between them during the demo:

```bash
git checkout workshop-base

# Create empty branches for each phase
git checkout -b workshop/harness
git checkout -b workshop/research
git checkout -b workshop/plan
git checkout -b workshop/refactor

# Return to base
git checkout workshop-base
```

---

## Phase 2 — Build the Harness (`workshop/harness`)

> **Principle demonstrated:** Harnesses Matter More Than Models

```bash
git checkout workshop/harness
```

### 2.1 Playwright E2E tests

Create the Playwright project and write tests for the steel thread:

| Step | File | Exercise |
|------|------|----------|
| 1 | `tests/e2e/add-to-cart.spec.ts` | [02_build_the_harness.md](02_build_the_harness.md) — Exercise 1 |
| 2 | `tests/e2e/view-cart.spec.ts` | [02_build_the_harness.md](02_build_the_harness.md) — Exercise 2 |
| 3 | `tests/e2e/cart-quantity.spec.ts` | [02_build_the_harness.md](02_build_the_harness.md) — Exercise 3 |

**Verify:**
```bash
npx playwright test
# All 3 specs pass against the running Docker container
```

### 2.2 Unit tests (xUnit)

Add unit tests that lock down the service layer:

| Step | File | Target |
|------|------|--------|
| 1 | `ShoppingCartServiceTests.cs` | `AddToCartAsync()` — item added, quantity, price |
| 2 | `PriceCalculationTests.cs` | Tax, discounts, currency formatting |

**Verify:**
```bash
dotnet test
# All unit tests pass
```

### 2.3 Linter configuration

Configure `dotnet format` with `.editorconfig` rules. Ensure error messages read as remediation instructions.

**Verify:**
```bash
dotnet format --verify-no-changes
# Exit code 0 — no violations
```

### 2.4 Commit the green baseline

```bash
git add -A
git commit -m "Green baseline: Playwright E2E + unit tests + linter for add-to-cart steel thread"
```

**Exit gate:** All harnesses green. This commit is the baseline that must stay green throughout refactoring.

---

## Phase 3 — Research (`workshop/research`)

> **Principle demonstrated:** Decompose-Route-Recompose (Research phase)

```bash
git checkout workshop/research
```

### 3.1 Launch agent in fresh context

Open a **new** agent session (fresh context window). Give the agent this prompt:

> See [03_research_the_steel_thread.md](03_research_the_steel_thread.md) for the full agent prompt.

### 3.2 Review the output

The agent should produce `docs/adc/2026-03-31--extract-cart-service/research.md` containing:
- [ ] Controllers involved (with file paths)
- [ ] Services involved (with file paths and line numbers)
- [ ] Data access layer details
- [ ] Razor views involved
- [ ] Key observations about patterns, coupling, complexity
- [ ] Entry points for the steel thread

**Verify:** `research.md` exists in the ADC directory and covers all layers of the add-to-cart flow.

```bash
git add docs/adc/2026-03-31--extract-cart-service/research.md
git commit -m "Research phase: add-to-cart steel thread analysis"
```

---

## Phase 4 — Plan (`workshop/plan`)

> **Principle demonstrated:** Decompose-Route-Recompose (Plan phase)

```bash
git checkout workshop/plan
# Bring research.md forward
git checkout workshop/research -- docs/adc/2026-03-31--extract-cart-service/research.md
```

### 4.1 Launch agent in fresh context

Open a **new** agent session (fresh context window). The agent reads only the ADC's `research.md` — not the full codebase.

> See [04_plan_the_refactoring.md](04_plan_the_refactoring.md) for the full agent prompt.

### 4.2 Human review gate

This is the highest-leverage review point. Review `plan.md` for:
- [ ] Sensible ordering of refactoring steps
- [ ] No unnecessary scope creep beyond the steel thread
- [ ] Risk areas identified with mitigation strategies
- [ ] DI registration changes accounted for
- [ ] All harness tests expected to stay green

**Verify:** `plan.md` exists in the ADC directory with ordered steps, file lists, and risk areas.

```bash
git add docs/adc/2026-03-31--extract-cart-service/plan.md
git commit -m "Plan phase: refactoring steps for add-to-cart extraction"
```

---

## Phase 5 — Refactor (`workshop/refactor`)

> **Principles demonstrated:** Physics Thinking + Harness feedback loops

```bash
git checkout workshop/refactor
# Bring plan.md forward
git checkout workshop/plan -- docs/adc/2026-03-31--extract-cart-service/plan.md
```

### 5.1 Launch agent in fresh context

Open a **new** agent session (fresh context window). The agent reads only the ADC's `plan.md` and the harness specs.

> See [05_implement_with_feedback_loops.md](05_implement_with_feedback_loops.md) for the full agent prompt.

### 5.2 Watch for the "wow" moments

During the refactoring, watch for these demonstrations:

| Moment | What happens | Principle |
|--------|-------------|-----------|
| **Compiler catch** | C# refuses to build after interface change. Agent reads error, updates callers. | Physics Thinking |
| **Unit test catch** | Price calculation returns wrong value. Agent reads "Expected: $29.99, Actual: $0.00" and fixes. | Harness as teacher |
| **Playwright catch** | "Add to cart" button stops working. Agent reads Playwright output and traces to routing change. | The "wow" moment |

### 5.3 Verify final state

```bash
# All harnesses green
dotnet format --verify-no-changes
dotnet test
npx playwright test

# Inspect the diff
git diff workshop-base..workshop/refactor --stat
```

**Exit gate:** All tests green. Refactored code is demonstrably cleaner.

---

## Workshop Day Timeline

| Time | Phase | Branch | Exercise Doc |
|------|-------|--------|-------------|
| 0:00 | Orient & Setup | `workshop-base` | [00_get_orientated.md](00_get_orientated.md) |
| 0:10 | Build the Harness | `workshop/harness` | [02_build_the_harness.md](02_build_the_harness.md) |
| 0:30 | Research the Steel Thread | `workshop/research` | [03_research_the_steel_thread.md](03_research_the_steel_thread.md) |
| 0:45 | Plan the Refactoring | `workshop/plan` | [04_plan_the_refactoring.md](04_plan_the_refactoring.md) |
| 1:00 | Implement with Feedback Loops | `workshop/refactor` | [05_implement_with_feedback_loops.md](05_implement_with_feedback_loops.md) |
| 1:30 | The "Wow" Moment (self-correction) | `workshop/refactor` | — |
| 1:40 | Wrap-up & Discussion | — | — |

> **Total:** ~2 hours. Protect the harness and refactor phases — they carry the most value.

---

## Pre-Flight Checklist (Day Of)

- [ ] Docker Desktop running
- [ ] `docker compose up -d` — store browsable at `http://localhost:80`
- [ ] Admin panel accessible at `http://localhost:80/admin`
- [ ] All branches created and verified
- [ ] Playwright tests pass against running container
- [ ] Unit tests pass
- [ ] Agent tooling installed and responsive
- [ ] Screen sharing / projector configured
- [ ] Fresh terminal windows ready for each phase

---

*See individual exercise files for detailed instructions for each phase.*
