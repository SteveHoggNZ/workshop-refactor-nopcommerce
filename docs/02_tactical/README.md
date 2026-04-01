# 02 — Tactical

> **Level:** Tactical — *How will we execute the strategy?*

---

## Purpose

This document details the branch architecture and execution mechanics for the [Strategy](../01_strategy/README.md). It answers: *Exactly which branches exist? What does the agent do in each phase? How does the harness work?*

---

## Branch Architecture

```
main  (upstream nopCommerce — untouched)
 │
 └── workshop-base                    ← Golden path. Clean nopCommerce + Docker verified.
      │
      ├── workshop/harness            ← Playwright E2E + unit tests for steel thread (green baseline)
      │
      ├── workshop/research           ← Agent-produced research.md mapping the steel thread
      │
      ├── workshop/plan               ← Agent-produced plan.md for the refactoring
      │
      └── workshop/refactor           ← The refactoring itself, guided by harnesses
```

Each branch represents a phase of the RPI methodology. The facilitator can start from any branch to demonstrate a specific phase, or run through all phases sequentially.

Phase artefacts produced during each branch live in `docs/adc/` — see [Strategy: Agent Decision Context](../01_strategy/README.md#agent-decision-context-adc--where-artefacts-live) for why. The current extraction lives at `docs/adc/2026-03-31--extract-cart-service/`.

---

## Branch 0 — `workshop-base` (The Golden Path)

**Purpose:** The known-good reference state. nopCommerce running cleanly in Docker.

**Contents:**
- Unmodified nopCommerce source (or minimal changes for Docker/workshop setup)
- `docker-compose.yml` verified and tested
- Application boots, seed data loaded, store is browsable
- `.claude/CLAUDE.md` or `AGENTS.md` with project-specific agent instructions

**Setup verification:**
```bash
docker compose up -d
# Wait for SQL Server + nopCommerce to initialise
# Browse to http://localhost:80 — store front page loads
# Browse to http://localhost:80/admin — admin panel accessible
```

---

## Branch 1 — `workshop/harness` (Build the Safety Net)

**Purpose:** Demonstrate harness-first development. Build automated tests *before* any refactoring.

**What gets built:**

### Playwright E2E Tests

End-to-end tests that capture the current behaviour of the steel thread:

| Test file | Scenario | Key assertion |
|-----------|----------|---------------|
| `add-to-cart.spec.ts` | Browse catalogue → click product → add to cart | Cart badge shows "1" item |
| `view-cart.spec.ts` | Add item → navigate to cart page | Product name, quantity, and price visible |
| `cart-quantity.spec.ts` | Add item → update quantity → verify total | Cart total recalculates correctly |

### Unit Tests (xUnit)

Tests that lock down the service layer before refactoring:

| Test class | Target | Key assertions |
|------------|--------|----------------|
| `ShoppingCartServiceTests` | `IShoppingCartService.AddToCartAsync()` | Correct item added, quantity updated, price calculated |
| `PriceCalculationTests` | `IPriceCalculationService` | Tax, discounts, currency formatting |

### Linter Configuration

- `dotnet format` configured with `.editorconfig` rules
- StyleCop or equivalent analysers enabled
- **Error messages configured as remediation instructions** — not just "violation" but "Expected: PascalCase method name. Found: camelCase. Rename to `CalculateTotal`."

**Exit criteria:** All harnesses green against the unmodified codebase. This is the baseline.

---

## Branch 2 — `workshop/research` (Agent Researches the Codebase)

**Purpose:** Demonstrate the Research phase of RPI. Agent explores the codebase without writing any production code.

**Agent task:**
> "Research the add-to-cart flow in this nopCommerce codebase. Start from the UI and trace through to the database. Produce a `research.md` file documenting: which files are involved, how they connect, what patterns are used, and where the complexity lives."

**Expected output — `docs/adc/<date>--<name>/research.md`:**
- Controllers involved (`ShoppingCartController`)
- Services involved (`ShoppingCartService`, `PriceCalculationService`, `ProductAttributeService`)
- Data access layer (`IRepository<ShoppingCartItem>`)
- Razor views involved
- Key observations: god class patterns, tight coupling, areas of concern
- File paths and line numbers for key entry points

**Why a fresh context window:** The agent reads the full codebase structure, explores files, and compresses its findings into a dense document. This document is the *only* thing that carries forward to Phase 2. The codebase itself is not re-read.

---

## Branch 3 — `workshop/plan` (Agent Plans the Refactoring)

**Purpose:** Demonstrate the Plan phase of RPI. Agent reads `research.md` and produces an implementation plan.

**Agent task:**
> "Read research.md. Plan a refactoring of the add-to-cart flow that: (1) extracts a clean `CartService` from the god-class `ShoppingCartService`, (2) introduces clear interfaces, (3) keeps all existing Playwright E2E tests green. Produce a `plan.md` with specific files to modify, the order of changes, and risk areas."

**Expected output — `docs/adc/<date>--<name>/plan.md`:**
- Ordered list of refactoring steps
- Files to create, modify, and delete
- Interface definitions for extracted services
- Risk areas (what might break, how the harness will catch it)
- Dependency injection registration changes
- Migration notes for callers of the old service

**Human review gate:** The plan is reviewed before implementation begins. This is the highest-leverage review point — reviewing architecture, not individual lines of code.

---

## Branch 4 — `workshop/refactor` (Agent Implements the Plan)

**Purpose:** Demonstrate autonomous execution with harness feedback loops.

**Agent task:**
> "Read plan.md. Implement the refactoring step by step. After each step, run the full test suite. Do not proceed to the next step until all tests pass. If a test fails, read the failure output and fix the issue before continuing."

**The feedback loop in action:**

```
Agent makes change → Run tests → Tests pass? → Next step
                                    ↓ No
                        Read failure output → Fix → Re-run tests
```

**Key moments to highlight:**
1. **Compiler catches type errors** — C# refuses to build when an interface changes. The agent reads the compiler output and updates callers. (Physics)
2. **Unit test catches logic regression** — price calculation returns wrong value. Agent reads "Expected: $29.99, Actual: $0.00" and finds the missing assignment. (Harness as teacher)
3. **Playwright catches UI regression** — "Add to cart" button stops working after a controller change. Agent reads the Playwright output and traces back to the routing change. (The "wow" moment)

**Exit criteria:** All harnesses green. Refactored code is demonstrably cleaner than the original.

---

## Docker Environment

All workshop phases run against nopCommerce in Docker:

```yaml
# docker-compose.yml provides:
# - SQL Server 2022 (or PostgreSQL)
# - nopCommerce application
# - Seed data (sample products, categories)
```

**Target startup time:** < 3 minutes from `docker compose up` to a browsable store.

---

## Agent Configuration

### AGENTS.md / CLAUDE.md

Project-specific instructions for the AI agent:

```markdown
# nopCommerce Workshop Agent Instructions

## Architecture
- This is an ASP.NET Core MVC application with a layered architecture
- Services are in Nop.Services, data access in Nop.Data, web layer in Nop.Web
- Dependency injection is configured in Nop.Web.Framework

## Conventions
- Follow existing naming patterns (PascalCase for public members)
- New services must implement an interface and be registered in DI
- Use async/await throughout — all data access is async

## Testing
- Unit tests use xUnit and Moq
- Run tests with: dotnet test
- Playwright tests: npx playwright test

## Constraints
- Do NOT modify database schema in this workshop
- Do NOT change the plugin architecture
- Focus only on the shopping cart steel thread
```

---

## Facilitation Flow

| Phase | Duration | Branch | Key Principle |
|-------|----------|--------|---------------|
| Orient & Setup | 10 min | `workshop-base` | — |
| Build the Harness | 20 min | `workshop/harness` | Harnesses Matter More Than Models |
| Research the Steel Thread | 15 min | `workshop/research` | Decompose-Route-Recompose (R) |
| Plan the Refactoring | 15 min | `workshop/plan` | Decompose-Route-Recompose (P) |
| Implement with Feedback Loops | 30 min | `workshop/refactor` | Physics Thinking + Harness feedback |
| The "Wow" Moment (self-correction) | 10 min | `workshop/refactor` | All three principles together |
| Wrap-up & Discussion | 15 min | — | — |

> **Total:** ~2 hours. The harness and refactor phases are the highest-value sections and should be protected.

---

*See [`../03_plans/README.md`](../03_plans/README.md) for the step-by-step preparation checklist.*
