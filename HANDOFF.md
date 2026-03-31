# Handoff: nopCommerce Brownfield Workshop — Build & Prove the Harness

## Context

We're building a workshop that demonstrates three principles from our knowledge base working together in a live demo:

1. **Decompose-Route-Recompose (RPI)** — Research → Plan → Implement in fresh context windows, each producing a dense handoff artefact
2. **Physics Thinking** — Structural enforcement (compiler, linter, tests) vs law (prompt instructions). Physics can't be ignored.
3. **Harnesses Matter More Than Models** — Linters where error messages double as remediation instructions; test failures teach the agent what broke

The steel thread is the **add-to-cart flow**: Browse → Product → Add to Cart → View Cart. We're extracting a clean `CartService` from the `ShoppingCartService` god class (1,976 lines).

## What's Done

Everything is committed on the `workshop` branch:

- **`CLAUDE.md`** — Agent instructions with steel thread scope, constraints, key UI selectors, and verification commands
- **`playwright.config.ts`** + **`package.json`** — Playwright infrastructure targeting `http://localhost:80`
- **6 Playwright E2E tests** in `tests/e2e/`:
  - `add-to-cart.spec.ts` — Add from catalog page + product detail page
  - `view-cart.spec.ts` — Verify product name, quantity, price on cart page
  - `cart-quantity.spec.ts` — Update quantity, verify subtotal recalculates
- **`.editorconfig`** — Already existed in the repo with comprehensive C# naming/formatting rules
- **`docs/`** — Full 4-level workshop documentation (vision, strategy, tactical, plans with exercise files)
- **`.gitignore`** — Updated to exclude `node_modules/`, Playwright report artifacts

## What You Need To Do

### Phase 1: Get the harness green

```bash
cd /Users/arinco/Projects/workshops/nopcommerce
git checkout workshop

# Start the store
docker compose up -d
# Wait ~2 minutes for SQL Server + nopCommerce to initialise
# Verify: http://localhost:80 shows the store front

# Install Playwright
npm install
npx playwright install --with-deps chromium

# Run the E2E tests
npx playwright test
```

**If tests fail:** The tests target `/digital-downloads` as the category for simple products (no required attributes). If the seed data uses different product names or categories, adjust the test URLs. The key selectors are documented in `CLAUDE.md` under "Key Selectors."

**If the store doesn't start:** Check `docker compose logs nopcommerce` — common issue is SQL Server not being ready. The Dockerfile builds from .NET 10 SDK, which requires the `global.json` spec of `10.0.100`.

### Phase 2: Verify the linter harness

```bash
# Requires .NET 10 SDK installed locally
dotnet format --verify-no-changes
```

### Phase 3: Run the existing .NET tests

```bash
dotnet test
```

### Phase 4: Research (fresh context window)

Once all harnesses are green, open a **new agent session** and give it the research prompt from `docs/03_plans/03_research_the_steel_thread.md`. The agent should produce `research.md`.

### Phase 5: Plan (fresh context window)

Open another **new agent session**. Give it `research.md` and the plan prompt from `docs/03_plans/04_plan_the_refactoring.md`. The agent should produce `plan.md`.

**Review `plan.md` before proceeding** — this is the highest-leverage human review point.

### Phase 6: Implement (fresh context window)

Open a final **new agent session**. Give it `plan.md` and the implementation prompt from `docs/03_plans/05_implement_with_feedback_loops.md`. Watch for the three "wow" moments described in that doc.

## Key Files

| File | Purpose |
|------|---------|
| `CLAUDE.md` | Agent instructions — read this first |
| `playwright.config.ts` | Playwright config, baseURL = localhost:80 |
| `tests/e2e/*.spec.ts` | The 6 E2E tests (the harness) |
| `.editorconfig` | Linter rules (already existed in the repo) |
| `docker-compose.yml` | Docker environment (SQL Server + nopCommerce) |
| `src/Libraries/Nop.Services/Orders/ShoppingCartService.cs` | The god class (1,976 lines) — refactoring target |
| `src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs` | Controller entry points for add-to-cart |
| `docs/03_plans/*.md` | Exercise files with agent prompts for each phase |

## Important Notes

- **The `workshop` branch is the base** — all phase branches should be created from here
- **The E2E tests haven't been run yet** — they parse correctly (`npx playwright test --list` shows all 6) but need Docker running to execute
- **nopCommerce uses jQuery + AJAX** for add-to-cart — the tests use `waitForResponse` to handle the async flow
- **The hidden `#updatecart` button** in the cart page is triggered by `onchange` on the quantity input — the tests dispatch the change event directly
- **Digital downloads** was chosen as the test category because those products typically don't require attribute selection (size, colour), making the add-to-cart path simple
- **The `.editorconfig` is the project's own** — it already has error-level naming conventions that will act as the linter harness. We didn't need to add anything.
