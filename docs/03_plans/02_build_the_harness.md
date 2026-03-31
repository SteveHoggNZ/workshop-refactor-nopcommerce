# 02 — Build the Harness

> **Duration:** ~20 minutes | **Branch:** `workshop/harness`
> **Principle:** Harnesses Matter More Than Models

---

## Why Harness First?

The harness is the agent's teacher. When a Playwright test fails with "Expected: cart contains 1 item. Actual: cart is empty," the agent knows exactly what broke and where to look. Compare that to a prompt saying "be careful with the cart logic" — distant, generic, easy to ignore.

This is **physics vs law**. The prompt is law (the agent *should* follow it). The test is physics (the agent *cannot* ignore a red test and claim success).

**Rule:** If a human has to manually check something, the harness is incomplete.

---

## Exercise 1 — Playwright E2E: Add to Cart

> **File:** `tests/e2e/add-to-cart.spec.ts`

### What to test

1. Navigate to the store front page
2. Browse to a product (via category or direct URL)
3. Click "Add to cart"
4. Verify the cart badge/indicator shows 1 item

### Agent prompt

```
Create a Playwright E2E test in tests/e2e/add-to-cart.spec.ts that:
1. Navigates to the nopCommerce store at the baseURL
2. Finds a product in the catalogue (use a product from the seed data)
3. Clicks "Add to cart"
4. Asserts that the shopping cart indicator shows the item was added

The store is running at http://localhost:80. Use the existing playwright.config.ts.
Do NOT modify any application code. This test must pass against the unmodified codebase.
```

### What to observe

- The agent needs to explore the UI to find the right selectors
- It may need to handle product attribute selection (size, colour) before add-to-cart works
- nopCommerce uses Ajax for add-to-cart — the agent needs to wait for the response

### Verify

```bash
npx playwright test add-to-cart
# Should pass ✅
```

---

## Exercise 2 — Playwright E2E: View Cart

> **File:** `tests/e2e/view-cart.spec.ts`

### What to test

1. Add an item to cart (reuse the flow from Exercise 1)
2. Navigate to the shopping cart page
3. Verify the product name, quantity, and price are visible

### Agent prompt

```
Create a Playwright E2E test in tests/e2e/view-cart.spec.ts that:
1. Adds a product to the shopping cart (same flow as add-to-cart.spec.ts)
2. Navigates to the cart page
3. Asserts that the cart page shows:
   - The correct product name
   - Quantity of 1
   - A visible price

The store is running at http://localhost:80. This test must pass against the unmodified codebase.
```

### Verify

```bash
npx playwright test view-cart
# Should pass ✅
```

---

## Exercise 3 — Playwright E2E: Cart Quantity Update

> **File:** `tests/e2e/cart-quantity.spec.ts`

### What to test

1. Add an item to cart
2. Navigate to cart page
3. Update quantity to 2
4. Verify the subtotal recalculates

### Agent prompt

```
Create a Playwright E2E test in tests/e2e/cart-quantity.spec.ts that:
1. Adds a product to the shopping cart
2. Navigates to the cart page
3. Changes the quantity from 1 to 2
4. Clicks the update button
5. Asserts that the cart subtotal has changed (should be roughly 2x the unit price)

The store is running at http://localhost:80. This test must pass against the unmodified codebase.
```

### Verify

```bash
npx playwright test cart-quantity
# Should pass ✅
```

---

## Exercise 4 — Unit Tests: ShoppingCartService

> **File:** `tests/unit/ShoppingCartServiceTests.cs`

### What to test

Unit tests that lock down the behaviour of `ShoppingCartService.AddToCartAsync()`:

- Adding an item returns the correct `ShoppingCartItem`
- Adding a duplicate item increments quantity (not a new row)
- Price is calculated correctly for the added item

### Agent prompt

```
Create xUnit unit tests for ShoppingCartService.AddToCartAsync() in the nopCommerce codebase.

Use Moq to mock dependencies (IRepository<ShoppingCartItem>, IProductService, etc.).

Test that:
1. Adding a product creates a ShoppingCartItem with correct ProductId and Quantity
2. Adding the same product again increments the existing item's quantity
3. The correct price is associated with the cart item

Place tests in the appropriate test project. Follow existing test conventions in the codebase.
```

### Verify

```bash
dotnet test --filter "ShoppingCartServiceTests"
# Should pass ✅
```

---

## Exercise 5 — Linter as Feedback Loop

### Configure dotnet format

Ensure `.editorconfig` includes rules for the patterns we care about:

```ini
# Naming conventions
dotnet_naming_rule.public_members_must_be_pascal_case.severity = error
dotnet_naming_rule.public_members_must_be_pascal_case.symbols = public_symbols
dotnet_naming_rule.public_members_must_be_pascal_case.style = pascal_case_style

dotnet_naming_symbols.public_symbols.applicable_kinds = method, property, event
dotnet_naming_symbols.public_symbols.applicable_accessibilities = public

dotnet_naming_style.pascal_case_style.capitalization = pascal_case
```

### Why this matters for agents

When the linter says:

> `error: Expected PascalCase method name. Found: 'calculateTotal'. Rename to 'CalculateTotal'.`

That error message **is** the remediation instruction. The agent reads the error and knows exactly what to do. This is what "harnesses matter more than models" means in practice — the error output teaches the agent.

### Verify

```bash
dotnet format --verify-no-changes
# Exit code 0 — clean ✅
```

---

## Green Baseline Checkpoint

All harnesses must be green before proceeding to the research phase.

```bash
# Run everything
dotnet format --verify-no-changes && \
dotnet test && \
npx playwright test

echo "✅ Green baseline established"
```

### Commit

```bash
git add -A
git commit -m "Green baseline: Playwright E2E + unit tests + linter for add-to-cart steel thread"
git push origin workshop/harness
```

---

## Key Takeaways for the Audience

1. **The harness was built before any refactoring** — this is the safety net
2. **Playwright tests capture user-visible behaviour** — not implementation details
3. **Unit tests lock down service logic** — the agent can refactor internals as long as the contract holds
4. **Linter errors are remediation instructions** — the agent reads them and self-corrects
5. **A failing test in the most recent context has maximum influence** — this is prompt recency in action

---

*Next: [03_research_the_steel_thread.md](03_research_the_steel_thread.md) — Agent researches the codebase*
