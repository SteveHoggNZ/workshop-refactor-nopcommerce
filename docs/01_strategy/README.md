# 01 — Strategy

> **Level:** Strategy — *Why are we doing things this way?*

---

## Purpose

This document explains the strategic approach for achieving the [Vision](../00_vision/README.md). It answers: *Why this codebase? Why this methodology? Why this order?*

---

## Strategic Approach

The core strategy is to:

1. **Use a real brownfield codebase** (nopCommerce) — not a contrived teaching example. The mess is genuine.
2. **Apply Research-Plan-Implement (RPI)** — each phase in a fresh context window, producing dense handoff artefacts.
3. **Build harnesses before refactoring** — Playwright E2E, integration tests, and unit tests form the safety net. The agent never refactors without a green baseline.
4. **Let the agent self-correct via feedback loops** — failing tests, compiler errors, and linter output are the agent's teacher, not human code review.

---

## Why nopCommerce

| Criterion | nopCommerce |
|-----------|-------------|
| **Size** | 200k+ lines of C# — genuinely large, can't fit in context |
| **Legacy patterns** | Fat services, tight coupling, Razor/jQuery frontend |
| **Domain** | E-commerce — universally understood |
| **Tests** | Has existing test infrastructure — not starting from zero |
| **Docker** | Docker Compose included — runnable in minutes |
| **Licence** | GPL-3.0 — fine for workshop/education use |
| **Real** | Used by 60,000+ stores — not a toy example |

---

## The Research-Plan-Implement (RPI) Methodology

The core problem with brownfield AI work: **you can't dump a 200k-line codebase into a context window and say "refactor this."** The agent hits the "Dumb Zone" — when >40% of context is consumed by code, reasoning quality degrades significantly.

RPI solves this with three phases, each in a fresh context window:

```
Phase 1 — RESEARCH        Phase 2 — PLAN           Phase 3 — IMPLEMENT
┌──────────────────┐      ┌──────────────────┐      ┌──────────────────┐
│ Input:            │      │ Input:            │      │ Input:            │
│  • Codebase       │      │  • research.md    │      │  • plan.md        │
│  • Steel thread   │      │  • Constraints    │      │  • Harness specs  │
│                   │      │                   │      │                   │
│ Output:           │      │ Output:           │      │ Output:           │
│  • research.md    │ ───► │  • plan.md        │ ───► │  • Refactored code│
│  (dense summary)  │      │  (implementation  │      │  • Green harnesses│
│                   │      │   steps)          │      │                   │
└──────────────────┘      └──────────────────┘      └──────────────────┘
```

Each phase produces a **dense artefact** that carries forward only the essential context. The agent in Phase 3 never needs to read the full codebase — it reads `plan.md` and works on the specific files identified.

This is the onboarding analogy: *"You wouldn't drop a new hire into a 200k-line repo and say 'fix this.' You'd give them context progressively. Agents need the same treatment."*

---

## Agent Decision Context (ADC) — Where Artefacts Live

RPI produces artefacts — but where do they go? Loose `research.md` and `plan.md` files in the repo root become noise quickly, especially when a project has multiple extraction efforts running over weeks.

We adopt the **Agent Decision Context** pattern from the [Agentic Context Framework](https://github.com/ichbinsoftware/agentic-context-framework) and extend it for RPI. ACF's core idea: decisions about a codebase deserve the same rigour as the code itself — captured in versioned records with rationale, rejected alternatives, and rollback strategies.

Our extension: each ADC gets a **companion directory** containing its RPI phase artefacts:

```
docs/adc/
├── 2026-03-31--extract-cart-service.md        ← Decision record (the "why")
└── 2026-03-31--extract-cart-service/          ← Phase artefacts (the "what")
    ├── research.md                             ← Phase 1 output
    ├── plan.md                                 ← Phase 2 output
    └── handoff.md                              ← Agent context for Phase 3
```

The **decision record** captures: what we're doing, why, what we rejected, how to roll back, and which phase we're in. An agent picking up the work reads this first — it tells them where the project stands and what artefacts already exist.

The **phase artefacts** are the RPI handoff documents. They live alongside the decision because they're outputs of that specific decision process, not general project documentation.

This matters for three reasons:

1. **Multiple extractions don't collide** — each gets its own ADC and directory
2. **Decision trail persists** — future agents can see what was tried and rejected
3. **Clean repo root** — working documents don't pollute the top level

---

## The Harness-First Approach

Before any refactoring begins, we build the harness:

| Harness Layer | What it catches | Feedback quality |
|---------------|----------------|-----------------|
| **Compiler** (C#) | Type errors, missing references | Immediate, precise, physics |
| **Linter** (dotnet format, StyleCop) | Style drift, naming violations | Error messages as remediation instructions |
| **Unit tests** (xUnit) | Logic regressions in extracted services | Fast, specific, run on every change |
| **Integration tests** | Service interaction failures | Catches interface contract breaks |
| **Playwright E2E** | User-visible regressions | "The add-to-cart button doesn't work" — the ultimate safety net |

**The rule:** If a human has to manually check something, the harness is incomplete.

**Why harness-first matters for agents:** A failing test in the most recent context has maximum influence on the next generation (prompt recency). The agent reads "Expected: cart contains 1 item. Actual: cart is empty" and knows exactly what to fix. Compare this to a system prompt saying "be careful with the cart logic" — distant, generic, easy to ignore.

---

## The Steel Thread Selection

The add-to-cart flow was chosen because:

1. **Touches every layer** — frontend, controller, service, data access, database
2. **Universally understood** — every engineer knows what "add to cart" means
3. **Testable with Playwright** — the flow has a visible UI start and end
4. **Meaningful refactoring opportunity** — nopCommerce's `ShoppingCartService` is a classic "god class" with too many responsibilities
5. **Bounded scope** — it's one flow, not the entire application

---

## Physics vs Law in This Workshop

| Law (prompt instructions) | Physics (structural enforcement) |
|---------------------------|----------------------------------|
| "Don't break existing behaviour" | Playwright E2E tests that fail if behaviour changes |
| "Follow the existing coding style" | Linter configured to enforce style rules |
| "Make sure the cart logic is correct" | Unit tests that assert cart calculations |
| "Don't introduce type errors" | C# compiler that refuses to build |

**The principle:** For every instruction we *could* put in a prompt, ask: "What happens when the agent ignores this?" If the answer is "broken code ships," add physics.

---

## The Narrative Arc

```
Workshop Demo — A brownfield refactoring journey
──────────────────────────────────────────────────────────────────
 [1] Orient: What is nopCommerce?             → Agent researches the codebase
      ↓
 [2] Research: Map the steel thread           → Agent produces research.md
      ↓
 [3] Plan: Design the refactoring             → Agent produces plan.md (human reviews)
      ↓
 [4] Harness: Build the safety net            → Playwright E2E + unit tests (green baseline)
      ↓
 [5] Refactor: Extract and clean              → Agent implements, guided by failing tests
      ↓
 [6] Self-correct: Agent breaks something     → Harness catches it, agent fixes it
      ↓
 [7] Verify: All harnesses green              → Refactoring is complete and verified
```

---

*See [`../02_tactical/README.md`](../02_tactical/README.md) for the branch architecture and execution mechanics.*
