# 04 — Plan the Refactoring

> **Duration:** ~15 minutes | **Branch:** `workshop/plan`
> **Principle:** Decompose-Route-Recompose — Plan phase

---

## Why Plan in a Separate Phase?

The research agent consumed significant context reading the codebase. If we continued in the same session, we'd be deep in the "Dumb Zone" — the agent has read thousands of lines of C# and its reasoning capacity is degraded.

Instead, we open a **fresh context window**. The planning agent reads only `research.md` — a dense, compressed summary. It has maximum reasoning capacity applied to minimum input. This is the sweet spot.

**The rule:** The planning agent never reads the codebase. It reads the ADC's `research.md` and produces `plan.md` in the same ADC directory.

---

## Setup

```bash
git checkout workshop/plan

# Bring research.md forward from the research branch
git checkout workshop/research -- docs/adc/2026-03-31--extract-cart-service/research.md
```

Open a **fresh agent session** (new context window).

---

## The Agent Prompt

```
Read docs/adc/2026-03-31--extract-cart-service/research.md. This document describes
the add-to-cart flow in a nopCommerce codebase. Your job is to plan a refactoring.

Goal: Extract a clean, focused CartService from the god-class ShoppingCartService.
The new service should handle only the core add-to-cart logic. Everything else
stays in ShoppingCartService for now.

Constraints:
- All existing Playwright E2E tests must stay green throughout
- All existing unit tests must stay green throughout
- Do NOT modify database schema
- Do NOT change the plugin architecture
- New services must implement an interface and be registered in DI
- Use async/await throughout

Produce a file called docs/adc/2026-03-31--extract-cart-service/plan.md with:

## 1. Refactoring Steps
An ordered list of steps. Each step should be:
- Small enough to implement and test independently
- Described with the specific files to create/modify
- Clear about what moves where

## 2. New Interfaces
Define the interface(s) for the extracted service(s).
Show the method signatures.

## 3. DI Registration
Specify exactly where and how to register the new service(s).

## 4. Migration Plan for Callers
Which files currently call the methods being extracted?
How should they be updated to use the new service?

## 5. Risk Areas
What might break? How will the harness catch it?
For each risk, identify which specific test would fail.

## 6. Verification Strategy
After each step, which tests should be run?
What does "done" look like?

Be specific. Include file paths from research.md. Another agent will read this
plan and implement it step by step without any additional context.
```

---

## What to Watch For

### The plan should demonstrate

- **Incremental steps** — not "Step 1: rewrite everything." Each step should be committable and testable.
- **Interface-first design** — define what the new service looks like before moving code
- **Awareness of DI** — the agent understands that extracting a service means registering it in the container
- **Risk awareness** — which tests will catch which failures
- **Caller migration** — the agent doesn't just extract code; it updates everything that calls the old code

### Red flags in the plan

- Steps that are too large ("Extract all cart logic into new service")
- Missing DI registration
- No mention of caller migration
- No connection between risks and specific tests
- Scope creep beyond the steel thread

---

## The Human Review Gate

**This is the highest-leverage review point in the entire workshop.**

You're reviewing architecture and approach — not individual lines of code. Ask:

- Does the step ordering make sense? Can each step be tested independently?
- Are the new interfaces clean? Do they have a single responsibility?
- Is the migration plan complete? Will any callers be missed?
- Are the risks realistic? Does the harness actually cover them?
- Is the scope contained to the steel thread?

If the plan needs revision, give the agent feedback and let it iterate. This is much cheaper than fixing a bad plan during implementation.

---

## Expected Output Structure

```markdown
# Refactoring Plan — Add-to-Cart Service Extraction

## 1. Refactoring Steps

### Step 1: Create ICartService interface
- Create: `src/Libraries/Nop.Services/Orders/ICartService.cs`
- Methods: AddItemAsync(), GetCartAsync(), UpdateQuantityAsync()
- No implementation yet — interface only

### Step 2: Create CartService implementation
- Create: `src/Libraries/Nop.Services/Orders/CartService.cs`
- Move AddToCartAsync() core logic from ShoppingCartService
- ShoppingCartService keeps validation, attribute handling, warnings
- CartService gets: item creation, quantity updates, persistence

### Step 3: Register in DI container
- Modify: `src/Libraries/Nop.Services/DependencyRegistrar.cs`
- Add: services.AddScoped<ICartService, CartService>()

### Step 4: Update ShoppingCartService to delegate
- Modify: ShoppingCartService to inject ICartService
- Replace direct cart manipulation with ICartService calls
- All existing tests should still pass — behaviour unchanged

### Step 5: Update controller references
- Modify: ShoppingCartController
- Where appropriate, inject ICartService directly
...

## 5. Risk Areas

| Risk | Harness that catches it | Severity |
|------|------------------------|----------|
| DI registration missing | App won't start — Playwright tests fail at navigation | High |
| Method signature mismatch | Compiler error — build fails | High |
| Cart logic regression | Unit test: "Expected 1 item, got 0" | Medium |
| UI flow broken | Playwright: add-to-cart.spec.ts fails | High |
```

---

## Commit

```bash
git add docs/adc/2026-03-31--extract-cart-service/plan.md docs/adc/2026-03-31--extract-cart-service/research.md
git commit -m "Plan phase: refactoring steps for add-to-cart extraction"
git push origin workshop/plan
```

---

## Key Takeaways for the Audience

1. **Fresh context, dense input** — the planning agent has maximum reasoning capacity because it's reading a summary, not the codebase
2. **Architecture review, not code review** — reviewing a plan is 10x faster than reviewing a PR
3. **The plan is the highest-leverage artefact** — a bad plan leads to wasted implementation cycles; a good plan makes implementation mechanical
4. **Each phase produces exactly one document** — research.md → plan.md → refactored code. This is Decompose-Route-Recompose in action.

---

*Next: [05_implement_with_feedback_loops.md](05_implement_with_feedback_loops.md) — Agent implements the plan with harness feedback*
