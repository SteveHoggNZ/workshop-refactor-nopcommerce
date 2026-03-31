# Refactoring Plan — Add-to-Cart Service Extraction

> Produced from `research.md`. Goal: Extract a focused `CartService` from the god-class `ShoppingCartService` (1,976 lines, 31 dependencies). Scope: the add-to-cart steel thread only.

---

## 1. Refactoring Steps

### Step 1: Create `ICartService` interface (interface-only, no implementation)

- **Create:** `src/Libraries/Nop.Services/Orders/ICartService.cs`
- Define the interface with method signatures extracted from the steel thread (see Section 2)
- No implementation yet — compile to ensure the interface is syntactically valid
- **Verify:** `dotnet build` succeeds. No tests affected (nothing references it yet).

### Step 2: Create `CartService` implementation with copy-paste from `ShoppingCartService`

- **Create:** `src/Libraries/Nop.Services/Orders/CartService.cs`
- **Copy** (not move) these methods from `ShoppingCartService` into `CartService`:
  - `AddToCartAsync` (line 1549) — core add-to-cart orchestration
  - `GetShoppingCartAsync` (line 753) — cart retrieval with caching
  - `FindShoppingCartItemInTheCartAsync` (line 1516) — item matching
  - `UpdateShoppingCartItemAsync` (line 1745) — quantity/attribute updates
  - `DeleteShoppingCartItemAsync` (line 586) — item removal with side effects
  - `GetShoppingCartItemWarningsAsync` (line 1124) — composite validation (delegates to sub-validators)
- **Also copy** the protected helpers these methods depend on:
  - `ShoppingCartItemIsEqualAsync` (line 153) — used by `FindShoppingCartItemInTheCartAsync`
- `CartService` constructor should inject only the dependencies these methods actually use (a subset of the 31). Determine the exact subset by tracing which fields each copied method references.
- The sub-validator methods (`GetStandardWarningsAsync`, `GetQuantityProductWarningsAsync`, `GetShoppingCartItemAttributeWarningsAsync`, `GetShoppingCartItemGiftCardWarningsAsync`, `GetRentalProductWarningsAsync`, `GetRequiredProductWarningsAsync`) stay in `ShoppingCartService` for now. `CartService` will delegate validation back to `IShoppingCartService.GetShoppingCartItemWarningsAsync()` — BUT SEE RISK NOTE: to avoid circular dependency, `CartService` should instead receive `IShoppingCartService` as a dependency and call validation through it. Alternatively, copy `GetShoppingCartItemWarningsAsync` and the sub-validators into `CartService` as well (simpler but larger extraction). **Recommended approach:** Copy `GetShoppingCartItemWarningsAsync` and all sub-validators into `CartService` since they are called within `AddToCartAsync`'s flow and this avoids circular DI.
- **Pricing methods** (`GetUnitPriceAsync`, `GetSubTotalAsync`) stay in `ShoppingCartService` — they're outside the steel thread scope.
- **Verify:** `dotnet build` succeeds. All tests pass (both old and new code exist; nothing calls the new code yet).

### Step 3: Register `CartService` in the DI container

- **Modify:** `src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs`
- **At line ~201** (near the existing `IShoppingCartService` registration), add:
  ```csharp
  services.AddScoped<ICartService, CartService>();
  ```
- **Verify:** `dotnet build` succeeds. All Playwright E2E tests pass (app starts correctly, DI resolves). All unit tests pass.

### Step 4: Update `ShoppingCartService` to delegate to `ICartService`

- **Modify:** `src/Libraries/Nop.Services/Orders/ShoppingCartService.cs`
- Add `ICartService` as a constructor dependency
- Replace the **bodies** of these methods with delegation calls:
  - `AddToCartAsync` → `return await _cartService.AddToCartAsync(...)`
  - `GetShoppingCartAsync` → `return await _cartService.GetShoppingCartAsync(...)`
  - `FindShoppingCartItemInTheCartAsync` → `return await _cartService.FindShoppingCartItemInTheCartAsync(...)`
  - `UpdateShoppingCartItemAsync` → `return await _cartService.UpdateShoppingCartItemAsync(...)`
  - `DeleteShoppingCartItemAsync` → `return await _cartService.DeleteShoppingCartItemAsync(...)`
  - `GetShoppingCartItemWarningsAsync` → `return await _cartService.GetShoppingCartItemWarningsAsync(...)`
- The original methods stay on `IShoppingCartService`'s interface — they just delegate now. This preserves backward compatibility for all callers.
- Remove the private fields and constructor params that are no longer needed by `ShoppingCartService` (only those exclusively used by the delegated methods — be conservative; leave any field used by remaining methods).
- **Critical:** Avoid circular DI. `ShoppingCartService` depends on `ICartService`. `CartService` must NOT depend on `IShoppingCartService`. This means `CartService` must be self-contained for validation (it has its own copies of the sub-validator methods).
- **Verify:** `dotnet build` succeeds. All Playwright E2E tests pass (the full add-to-cart flow works identically). All unit tests pass. `dotnet format --verify-no-changes` passes.

### Step 5: Update `ShoppingCartController` to inject `ICartService` directly (optional thinning)

- **Modify:** `src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs`
- Add `ICartService` as a constructor dependency
- In `AddProductToCart_Catalog()` (line 593) and `AddProductToCart_Details()` (line 791), replace `_shoppingCartService.AddToCartAsync(...)` calls with `_cartService.AddToCartAsync(...)`
- Replace `_shoppingCartService.GetShoppingCartAsync(...)` with `_cartService.GetShoppingCartAsync(...)`
- Replace `_shoppingCartService.FindShoppingCartItemInTheCartAsync(...)` with `_cartService.FindShoppingCartItemInTheCartAsync(...)`
- Replace `_shoppingCartService.GetShoppingCartItemWarningsAsync(...)` with `_cartService.GetShoppingCartItemWarningsAsync(...)`
- In `UpdateCart()` (line 1258), replace `_shoppingCartService.UpdateShoppingCartItemAsync(...)` with `_cartService.UpdateShoppingCartItemAsync(...)`
- Leave other `_shoppingCartService` calls (e.g., pricing, cart-level warnings, migration) untouched
- **Verify:** All Playwright E2E tests pass. All unit tests pass. `dotnet format --verify-no-changes` passes.

### Step 6: Clean up dead code in `ShoppingCartService`

- **Modify:** `src/Libraries/Nop.Services/Orders/ShoppingCartService.cs`
- Remove the copied-but-now-delegated method bodies and their associated private helper methods (the sub-validators, `ShoppingCartItemIsEqualAsync`, etc.)
- Simplify the constructor: remove dependencies that were only used by the removed methods
- Ensure the delegating wrappers remain on `IShoppingCartService` for backward compatibility
- **Verify:** `dotnet build` succeeds. All Playwright E2E tests pass. All unit tests pass. `dotnet format --verify-no-changes` passes.

---

## 2. New Interfaces

### `ICartService`

```csharp
// File: src/Libraries/Nop.Services/Orders/ICartService.cs

using Nop.Core.Domain.Customers;
using Nop.Core.Domain.Orders;
using Nop.Core.Domain.Catalog;

namespace Nop.Services.Orders;

/// <summary>
/// Core cart operations: add, update, remove, query.
/// </summary>
public partial interface ICartService
{
    /// <summary>
    /// Add a product to the shopping cart (or update quantity if already present)
    /// </summary>
    Task<IList<string>> AddToCartAsync(
        Customer customer,
        Product product,
        ShoppingCartType shoppingCartType,
        int storeId,
        string attributesXml = null,
        decimal customerEnteredPrice = decimal.Zero,
        DateTime? rentalStartDate = null,
        DateTime? rentalEndDate = null,
        int quantity = 1,
        bool addRequiredProducts = true,
        int? customWishlistId = null);

    /// <summary>
    /// Retrieve the customer's shopping cart
    /// </summary>
    Task<IList<ShoppingCartItem>> GetShoppingCartAsync(
        Customer customer,
        ShoppingCartType? shoppingCartType = null,
        int storeId = 0,
        int? productId = null,
        DateTime? createdFromUtc = null,
        DateTime? createdToUtc = null,
        int? customWishlistId = null);

    /// <summary>
    /// Find a matching item already in the cart
    /// </summary>
    Task<ShoppingCartItem> FindShoppingCartItemInTheCartAsync(
        IList<ShoppingCartItem> shoppingCart,
        ShoppingCartType shoppingCartType,
        Product product,
        string attributesXml = "",
        decimal customerEnteredPrice = decimal.Zero,
        DateTime? rentalStartDate = null,
        DateTime? rentalEndDate = null);

    /// <summary>
    /// Update a shopping cart item (quantity, attributes)
    /// </summary>
    Task<IList<string>> UpdateShoppingCartItemAsync(
        Customer customer,
        int shoppingCartItemId,
        string attributesXml,
        decimal customerEnteredPrice,
        DateTime? rentalStartDate = null,
        DateTime? rentalEndDate = null,
        int quantity = 1,
        bool resetCheckoutData = true);

    /// <summary>
    /// Delete a shopping cart item
    /// </summary>
    Task DeleteShoppingCartItemAsync(
        ShoppingCartItem shoppingCartItem,
        bool resetCheckoutData = true,
        bool ensureOnlyActiveCheckoutAttributes = false);

    /// <summary>
    /// Get warnings for a shopping cart item
    /// </summary>
    Task<IList<string>> GetShoppingCartItemWarningsAsync(
        Customer customer,
        ShoppingCartType shoppingCartType,
        Product product,
        int storeId,
        string attributesXml,
        decimal customerEnteredPrice,
        DateTime? rentalStartDate,
        DateTime? rentalEndDate,
        int quantity,
        bool addRequiredProducts,
        int shoppingCartItemId = 0,
        bool getStandardWarnings = true,
        bool getAttributeWarnings = true,
        bool getGiftCardWarnings = true,
        bool getRentalWarnings = true,
        bool getRequiredProductWarnings = true);
}
```

**Design notes:**
- Method signatures match `IShoppingCartService` exactly — this enables Step 4 (delegation) to be a one-line change per method.
- `partial` interface follows nopCommerce convention (allows plugin extensions).
- No pricing methods — those stay in `IShoppingCartService`.
- No cart-level warnings (`GetShoppingCartWarningsAsync`) — those stay in `IShoppingCartService`.
- No migration methods — those stay in `IShoppingCartService`.

---

## 3. DI Registration

**File:** `src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs`

**Location:** Near line 201, adjacent to the existing registration:

```csharp
// Existing:
services.AddScoped<IShoppingCartService, ShoppingCartService>();

// Add:
services.AddScoped<ICartService, CartService>();
```

**Lifetime:** `Scoped` (per-HTTP-request), matching `ShoppingCartService`.

**Ordering matters:** `ICartService` must be registered before `IShoppingCartService` if `ShoppingCartService` depends on `ICartService`. ASP.NET Core DI resolves dependencies lazily so registration order shouldn't strictly matter, but placing it immediately above the existing line makes the relationship clear.

---

## 4. Migration Plan for Callers

### Phase 1: Transparent delegation (Step 4)

After Step 4, **no caller needs to change**. `ShoppingCartService` still implements `IShoppingCartService` and delegates to `ICartService` internally. All existing callers continue to work.

**Known callers of the steel thread methods** (from research.md):

| Caller | File | Methods Used |
|--------|------|-------------|
| `ShoppingCartController` | `src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs` | `AddToCartAsync`, `GetShoppingCartAsync`, `FindShoppingCartItemInTheCartAsync`, `UpdateShoppingCartItemAsync`, `GetShoppingCartItemWarningsAsync` |
| `ShoppingCartModelFactory` (likely) | `src/Presentation/Nop.Web/Factories/ShoppingCartModelFactory.cs` | `GetShoppingCartAsync`, `GetShoppingCartItemWarningsAsync` |
| Other controllers/services | Various | `GetShoppingCartAsync` (read-only usage) |
| Plugin consumers | Various plugin projects | `IShoppingCartService.AddToCartAsync` (via the interface) |

### Phase 2: Direct injection (Step 5, controller only)

Only `ShoppingCartController` is updated in Phase 2. It gets a new `ICartService` dependency and calls it directly for the steel thread methods. Other callers remain on `IShoppingCartService`.

### Phase 3: Future (out of scope)

Other callers (model factories, other services, plugins) can be migrated to `ICartService` in future work. The delegation wrappers on `IShoppingCartService` ensure backward compatibility indefinitely.

---

## 5. Risk Areas

| # | Risk | Severity | Harness That Catches It | Specific Test |
|---|------|----------|------------------------|---------------|
| 1 | **Circular DI dependency** — `ShoppingCartService` → `ICartService` → `IShoppingCartService` → loop | **Critical** | App fails to start; all Playwright tests fail at first navigation | Any E2E test (e.g., `add-to-cart-catalog.spec.ts`) |
| 2 | **Missing DI registration** — `ICartService` not registered | **Critical** | App fails to start with `InvalidOperationException` | Any E2E test |
| 3 | **Method signature mismatch** — `ICartService` signatures don't match `ShoppingCartService` originals | **High** | Compiler error — `dotnet build` fails | Build step |
| 4 | **Incomplete dependency injection in `CartService`** — missing a service the copied methods need | **High** | Compiler error or `NullReferenceException` at runtime | Build step or Playwright `add-to-cart-catalog.spec.ts` |
| 5 | **Required product recursion breaks** — `AddToCartAsync` calls itself recursively for required products; if the recursive call goes through `IShoppingCartService` instead of `CartService`, behavior may differ | **High** | E2E test for add-to-cart if test products have required products (currently they don't, so this is a latent risk) | `add-to-cart-catalog.spec.ts` if products with required products are added |
| 6 | **Entity events not fired** — if repository calls change, plugins subscribing to `EntityInsertedEvent<ShoppingCartItem>` won't fire | **Medium** | No direct E2E test for this; would affect Facebook Pixel, Brevo, Omnisend plugins. Verify by checking repository calls are unchanged. | Manual inspection |
| 7 | **Per-request cache key mismatch** — `GetShoppingCartAsync` uses `IShortTermCacheManager` with specific cache keys from `NopOrderDefaults`. If cache behavior changes, stale cart data may be returned. | **Medium** | `add-to-cart-catalog.spec.ts` — cart badge count would be wrong | `add-to-cart-catalog.spec.ts` badge assertion |
| 8 | **Protected virtual methods no longer overridable** — plugins override `ShoppingCartService` protected methods. If those methods move to `CartService`, plugin overrides silently stop working. | **Medium** | No E2E test coverage. Mitigate by keeping methods `protected virtual` in `CartService`. | Manual inspection |
| 9 | **`dotnet format` violations** — new files don't match EditorConfig rules | **Low** | `dotnet format --verify-no-changes` fails | Format check |
| 10 | **Unit test coupling** — existing unit tests may mock `IShoppingCartService` and expect specific method calls; delegation changes the call chain | **Medium** | Unit tests fail | `dotnet test` |

### Mitigation Strategies

- **Risk 1 (Circular DI):** `CartService` must NOT depend on `IShoppingCartService`. It must be fully self-contained for validation (own copies of sub-validators) or accept validation as a separate injected service.
- **Risk 5 (Recursion):** The `addRequiredProductsToCartAsync` local function inside `AddToCartAsync` calls `AddToCartAsync` recursively. When this method moves to `CartService`, the recursive call must invoke `CartService.AddToCartAsync` (i.e., `this.AddToCartAsync`), not `IShoppingCartService.AddToCartAsync`.
- **Risk 8 (Protected virtual):** Keep all moved methods `protected virtual` in `CartService` to preserve the extension point pattern.
- **Risk 10 (Unit tests):** Run `dotnet test` after every step. If mocks break, update them to mock the new delegation path.

---

## 6. Verification Strategy

### After Every Step

Run all three harness checks:

```bash
dotnet format --verify-no-changes
dotnet test
npx playwright test
```

### Per-Step Expected Results

| Step | dotnet build | dotnet format | dotnet test | Playwright |
|------|-------------|---------------|-------------|------------|
| 1 (Interface) | ✅ | ✅ | ✅ No change | ✅ No change |
| 2 (Implementation) | ✅ | ✅ | ✅ No change | ✅ No change |
| 3 (DI Registration) | ✅ | ✅ | ✅ No change | ✅ No change |
| 4 (Delegation) | ✅ | ✅ | ✅ or fix mocks | ✅ Full flow works |
| 5 (Controller) | ✅ | ✅ | ✅ | ✅ Full flow works |
| 6 (Cleanup) | ✅ | ✅ | ✅ | ✅ Full flow works |

### "Done" Criteria

1. `ICartService` exists with 6 methods covering the add-to-cart steel thread
2. `CartService` implements `ICartService` with the extracted logic
3. `CartService` is registered in DI as `Scoped`
4. `ShoppingCartService` delegates steel thread methods to `ICartService`
5. `ShoppingCartController` injects and uses `ICartService` directly
6. All 6 Playwright E2E tests pass
7. All 1,073+ unit tests pass (same as baseline — 13 pre-existing failures)
8. `dotnet format --verify-no-changes` passes
9. No circular dependencies
10. No database schema changes
