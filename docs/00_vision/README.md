# 00 — Vision

> **Level:** Vision — *What are we trying to achieve?*

---

## Purpose

This document defines the north-star goal for the workshop. Every decision made at the strategy, tactical, and plan levels should trace back to the intent described here.

---

## Vision Statement

> **Demonstrate that AI coding agents can meaningfully refactor a large, legacy .NET codebase — using nopCommerce as a realistic brownfield application — by applying a disciplined methodology: Research-Plan-Implement, harness-first verification, and physics-based guardrails.**

Attendees do not watch slides about AI refactoring. They watch an agent research an unfamiliar codebase, build its own safety net, and refactor a steel thread end-to-end — with every step verified by automated harnesses, not human review.

---

## What We're Proving

Three principles from our knowledge base, working together in one live demo:

| Principle | What it means | How we prove it |
|-----------|--------------|-----------------|
| **Decompose-Route-Recompose** | Break complex brownfield work into Research → Plan → Implement phases, each with fresh context and dense handoff artefacts | The agent never tries to understand the entire codebase at once. Each phase produces a file (`research.md`, `plan.md`) that feeds the next. |
| **Physics Thinking** | Don't rely on prompts (law) to keep agents correct. Build structural mechanisms (physics) that make failure visible and self-correcting | The agent's correctness is enforced by compiler errors, unit tests, integration tests, and Playwright E2E — not by telling it "be careful" |
| **Harnesses Matter More Than Models** | The system around the model (tests, linters, feedback loops) matters more than the model itself | Linter errors double as remediation instructions. Failing Playwright tests tell the agent *what* broke and *where*. The harness is the teacher. |

---

## The "Steel Thread"

A steel thread is the thinnest possible end-to-end slice through a system. For nopCommerce, the steel thread is:

```
Browse catalogue → View product → Add to cart → View cart
```

This flow touches every layer of the application:
- **Frontend** — Razor views, jQuery, CSS
- **Controllers** — MVC routing and request handling
- **Services** — Business logic (pricing, inventory, cart management)
- **Data access** — Entity Framework, repository pattern
- **Database** — SQL Server

By refactoring along this single thread, we demonstrate real architectural improvement without trying to modernise the entire 200k+ line codebase.

---

## Success Criteria

A successful demo means the audience can answer **yes** to all of the following:

- [ ] The agent researched the codebase *before* writing any code
- [ ] A plan was produced and reviewed *before* implementation began
- [ ] Automated harnesses (tests, linting) were built *before* refactoring started
- [ ] The agent refactored a meaningful slice of legacy code
- [ ] When the agent broke something, the harness caught it and the agent self-corrected
- [ ] The refactored code is demonstrably cleaner than the original
- [ ] No human reviewed individual lines of code during the process — the harness did that job

---

## Audience

| Attribute | Detail |
|-----------|--------|
| Technical level | Mid-to-senior engineers |
| Expected familiarity | .NET/C# assumed; AI coding tools experience varies |
| Key concern | "How do I use AI on my *existing* codebase, not just greenfield?" |

---

## The "Wow" Moment

The moment the demo lands is when the agent breaks something during refactoring, a Playwright test catches it in real time, and the agent reads the failure output and self-corrects — without any human intervention.

That's the harness doing its job. That's physics, not law. That's why the system around the model matters more than the model.

---

*See [`../01_strategy/README.md`](../01_strategy/README.md) for how we plan to achieve this vision.*
