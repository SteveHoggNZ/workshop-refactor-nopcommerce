# nopCommerce Brownfield Refactoring Workshop

## Goal

Extract a clean `CartService` from the `ShoppingCartService` god class (1,976 lines) in `src/Libraries/Nop.Services/Orders/ShoppingCartService.cs`. Focus only on the **add-to-cart steel thread**: Browse → Product → Add to Cart → View Cart.

## Constraints

- All Playwright E2E tests must stay green after every change
- All unit tests must stay green after every change
- `dotnet format --verify-no-changes` must pass after every change
- Do NOT modify database schema or migrations
- Do NOT modify the plugin architecture
- Do NOT change files outside the steel thread scope
- New services must implement an interface and be registered in DI
- Use async/await throughout

## Steel Thread Scope

The add-to-cart flow touches these layers:

### UI Layer
- `src/Presentation/Nop.Web/Views/Shared/_ProductBox.cshtml` — catalog "Add to cart" button
- `src/Presentation/Nop.Web/Views/Product/_AddToCart.cshtml` — product detail "Add to cart" button
- `src/Presentation/Nop.Web/wwwroot/js/public.ajaxcart.js` — AJAX cart handler
- `src/Presentation/Nop.Web/Views/Shared/Components/OrderSummary/Default.cshtml` — cart page items

### Controller Layer
- `src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs`
  - `AddProductToCart_Catalog()` — catalog page add (simple products, no attributes)
  - `AddProductToCart_Details()` — product detail page add (with form/attributes)

### Service Layer (the god class)
- `src/Libraries/Nop.Services/Orders/ShoppingCartService.cs` — **refactoring target**
  - `AddToCartAsync()` — core add-to-cart logic
  - `GetShoppingCartAsync()` — retrieve cart for customer
  - `FindShoppingCartItemInTheCartAsync()` — find existing item
  - `GetShoppingCartItemWarningsAsync()` — validation
  - `UpdateShoppingCartItemAsync()` — quantity updates

### Data Layer
- `src/Libraries/Nop.Core/Domain/Orders/ShoppingCartItem.cs` — entity
- `src/Libraries/Nop.Data/Mapping/Builders/Orders/ShoppingCartItemBuilder.cs` — EF mapping

## Methodology: Decompose-Route-Recompose

Work in three separate phases, each in a fresh context window:

1. **Research** — Explore the codebase, produce `research.md`
2. **Plan** — Read only `research.md`, produce `plan.md`
3. **Implement** — Read only `plan.md`, implement step by step with test verification after each step

Phase artefacts and decision context live in `docs/adc/`. Read the current ADC before starting work:
- `docs/adc/2026-03-31--extract-cart-service.md` — decision record, rejected alternatives, risks, phase status
- `docs/adc/2026-03-31--extract-cart-service/research.md` — codebase analysis
- `docs/adc/2026-03-31--extract-cart-service/plan.md` — 6-step implementation plan

## Environment

```bash
docker compose up -d          # SQL Server 2022 + nopCommerce on port 80
npm install                   # Playwright dependencies
npx playwright install --with-deps chromium
```

The store must be running at http://localhost:80 before Playwright tests will pass. First startup takes ~2 minutes while SQL Server initialises. E2E tests target `/digital-downloads` (simple products, no required attributes).

## Verification Commands

After every change:
```bash
dotnet format --verify-no-changes
dotnet test
npx playwright test
```

If any command fails, read the error output, fix the issue, and re-run before proceeding.

## Key Selectors (for Playwright tests)

- Catalog add-to-cart button: `.product-box-add-to-cart-button`
- Product detail add-to-cart button: `.add-to-cart-button`
- Cart badge in header: `.header-links .cart-qty`
- Cart page product name: `.product-name`
- Cart page unit price: `.product-unit-price`
- Cart page quantity input: `.qty-input`
- Cart page subtotal: `.product-subtotal`
- Cart page update button: `#updatecart`
- Cart page URL: `/cart`
