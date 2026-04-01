# 03 — Research the Steel Thread

> **Duration:** ~15 minutes | **Branch:** `workshop/research`
> **Principle:** Decompose-Route-Recompose — Research phase

---

## Why a Separate Research Phase?

You can't dump a 200k-line codebase into a context window and say "refactor this." Past ~40% context usage, agent reasoning degrades — this is the "Dumb Zone." RPI solves this by giving each phase a fresh context window and a dense handoff artefact.

The research phase is the agent's onboarding. Just as you wouldn't drop a new hire into a 200k-line repo and say "fix this," you give the agent context progressively.

**The rule:** The agent reads the codebase. The output is `research.md`, stored in the ADC directory (`docs/adc/<date>--<name>/research.md`). That document — not the codebase — is what the next phase reads.

---

## Setup

```bash
git checkout workshop/research
```

Open a **fresh agent session** (new context window). The agent starts with no prior context about this codebase.

---

## The Agent Prompt

Give the agent this prompt verbatim (or adapt for your tooling):

```
Research the add-to-cart flow in this nopCommerce codebase.

Start from the UI layer and trace the complete flow through to the database.
For each layer, identify:
- The specific files involved (with full paths)
- The key methods/functions and their line numbers
- How this layer connects to the next

Produce a file called docs/adc/2026-03-31--extract-cart-service/research.md with these sections:

## 1. Entry Point (UI)
- Which Razor views handle the product page and cart?
- What JavaScript/jQuery handles the "Add to cart" click?
- What HTTP request does the UI send?

## 2. Controller Layer
- Which controller handles the add-to-cart request?
- What method is called? What parameters does it accept?
- What services does it call?

## 3. Service Layer
- Which service(s) handle the add-to-cart logic?
- Map the call chain: which methods call which?
- Identify the "god class" — the service that does too much
- What are its responsibilities? (List each distinct concern)

## 4. Data Access Layer
- How does the service persist cart items?
- Which repository/entity classes are involved?
- What's the database table structure?

## 5. Cross-Cutting Concerns
- How is dependency injection configured for these services?
- Are there any caching layers?
- Event/notification patterns?

## 6. Observations
- Where is the complexity? What makes this hard to refactor?
- What patterns are used well? What patterns are problematic?
- Which classes have too many responsibilities?
- Where are the natural seam lines for extraction?

Be specific. Include file paths and line numbers. This document will be read by
another agent in a fresh context who has never seen this codebase.
```

---

## What to Watch For

### During the research

- **The agent explores systematically** — it should start at the UI and trace inward, not jump around randomly
- **It reads files, not just file names** — watching the agent open `ShoppingCartService.cs` and scroll through 2000+ lines is visceral for the audience
- **It takes notes as it goes** — the output should build incrementally

### Signs of a good `research.md`

- File paths are **specific** (not "somewhere in the Services folder")
- Line numbers are **included** for key methods
- The god class is **identified by name** with its responsibilities listed
- The connection between layers is **explicit** (Controller calls Service method X, which calls Repository method Y)
- Observations include **refactoring opportunities**, not just descriptions

### Signs of a weak `research.md`

- Generic descriptions that could apply to any MVC app
- Missing file paths or line numbers
- No identification of the god class or its problems
- No observations about complexity or refactoring opportunities

---

## Expected Output Structure

The agent should produce `research.md` roughly like this (content will vary based on the codebase version):

```markdown
# Add-to-Cart Steel Thread — Research

## 1. Entry Point (UI)
- Product page view: `src/Presentation/Nop.Web/Views/Product/ProductTemplate.Simple.cshtml`
- Add-to-cart JS handler: [specific file and function]
- HTTP POST to: `/addproducttocart/details/{productId}/{shoppingCartTypeId}`
...

## 2. Controller Layer
- `ShoppingCartController.AddProductToCart_Details()` at [path]:[line]
- Accepts: productId, shoppingCartTypeId, form collection
- Calls: `_shoppingCartService.AddToCartAsync()`
...

## 3. Service Layer
- Primary service: `ShoppingCartService` at [path] — **this is the god class**
- 2,400+ lines, handles: [list of responsibilities]
- Also involved: `PriceCalculationService`, `ProductAttributeService`
...
```

---

## Review Checklist

Before committing, verify `research.md` covers:

- [ ] UI entry point (views, JavaScript, HTTP request)
- [ ] Controller (method name, parameters, service calls)
- [ ] Service layer (god class identified, responsibilities listed)
- [ ] Data access (repository, entity, table)
- [ ] Cross-cutting concerns (DI, caching, events)
- [ ] Observations with specific refactoring opportunities

---

## Commit

```bash
git add docs/adc/2026-03-31--extract-cart-service/research.md
git commit -m "Research phase: add-to-cart steel thread analysis"
git push origin workshop/research
```

---

## Key Takeaways for the Audience

1. **Fresh context window** — the agent started with zero knowledge of this codebase
2. **Dense handoff artefact** — `research.md` compresses hours of exploration into a document another agent can consume in seconds
3. **The codebase itself doesn't carry forward** — only the research document does. This is how you manage context in large codebases.
4. **Human review is lightweight** — you're reviewing a summary document, not 200k lines of code

---

*Next: [04_plan_the_refactoring.md](04_plan_the_refactoring.md) — Agent plans the refactoring from the research*
