# Refactoring Plan — Add-to-Cart Service Extraction (LSP-Verified)

> Produced from `research-lsp.md`. Goal: Extract a focused `CartService` from the god-class `ShoppingCartService` (1,976 lines, 31 dependencies). Scope: the add-to-cart steel thread only.
>
> This plan differs from `plan.md` by incorporating LSP-verified caller counts, the internal call graph, and the bidirectional coupling between `DeleteShoppingCartItemAsync` ↔ `UpdateShoppingCartItemAsync`.

---

## 1. Refactoring Steps

### Step 1: Create `ICartService` interface (interface-only)

- **Create:** `src/Libraries/Nop.Services/Orders/ICartService.cs`
- Define method signatures for the steel thread (see Section 2)
- No implementation — compile-only validation
- **Verify:** `dotnet build` succeeds. Nothing references it yet.

### Step 2: Create `CartService` implementation — copy from `ShoppingCartService`

- **Create:** `src/Libraries/Nop.Services/Orders/CartService.cs`
- **Copy** (not move) the following methods from `ShoppingCartService`:

**Core CRUD (steel thread):**
| Method | Line | Why |
|--------|------|-----|
| `AddToCartAsync` | 1549 | Core entry point; 10 callers (3 in controller, 2 self-calls, 5 in services/plugins/tests) |
| `GetShoppingCartAsync` | 753 | Cart retrieval; 40+ callers — most-used method |
| `FindShoppingCartItemInTheCartAsync` | 1516 | Duplicate detection; 4 callers |
| `UpdateShoppingCartItemAsync` | 1745 | Quantity update; 4 callers |
| `DeleteShoppingCartItemAsync` (entity overload) | 586 | Item removal; 13 callers. **Tightly coupled** with `UpdateShoppingCartItemAsync` — bidirectional calls |
| `DeleteShoppingCartItemAsync` (int overload) | 682 | Thin wrapper; delegates to entity overload |

**Validation (must move together — internal call graph):**
| Method | Line | Why |
|--------|------|-----|
| `GetShoppingCartItemWarningsAsync` | 1124 | Composite validator; 12 callers. Called by `AddToCartAsync` and `UpdateShoppingCartItemAsync` internally |
| `GetStandardWarningsAsync` | 330 | Called by composite validator (L1139) |
| `GetQuantityProductWarningsAsync` | 552 | Called by `GetStandardWarningsAsync` (L422, L452, L478, L490) |
| `GetShoppingCartItemAttributeWarningsAsync` | 801 | Called by composite validator (L1143); 8 external callers (Admin, factories, plugins) |
| `GetShoppingCartItemGiftCardWarningsAsync` | 1003 | Called by composite validator (L1147); 1 external caller |
| `GetRentalProductWarningsAsync` | 1054 | Called by composite validator (L1155); 1 external caller |
| `GetRequiredProductWarningsAsync` | 223 | Called by composite validator (L1151) AND `UpdateShoppingCartItemAsync` (L1791); recursive back to `GetShoppingCartItemWarningsAsync` (L292) |

**Helpers:**
| Method | Line | Why |
|--------|------|-----|
| `ShoppingCartItemIsEqualAsync` | 153 | Used by `FindShoppingCartItemInTheCartAsync` (L1528). Also used by `MoveItemToCustomWishlistAsync` (L1819) — but that stays in `ShoppingCartService`, so it will need its own copy or call through. |
| `IsCustomerShoppingCartEmptyAsync` | 204 | Used by `DeleteShoppingCartItemAsync` (L635) to update the customer flag |

- **Determine constructor dependencies** by tracing which fields each copied method references. Expected subset (~22 of 31):
  - `_sciRepository`, `_productService`, `_productAttributeParser`, `_productAttributeService`
  - `_customerService`, `_genericAttributeService`, `_permissionService`
  - `_aclService`, `_storeMappingService`, `_storeContext`
  - `_localizationService`, `_dateRangeService`, `_giftCardService`
  - `_shippingService`, `_shortTermCacheManager`, `_eventPublisher`
  - `_shoppingCartSettings`, `_orderSettings`, `_catalogSettings`
  - `_httpContextAccessor`, `_linkGenerator`, `_urlRecordService`
  - Dependencies NOT needed: `_priceCalculationService`, `_priceFormatter`, `_currencyService`, `_storeService`, `_staticCacheManager`, `_checkoutAttributeParser`, `_checkoutAttributeService`, `_dateTimeHelper`, `_workContext`
- **Critical design decision:** `CartService` is fully self-contained. It does NOT depend on `IShoppingCartService`. This prevents circular DI.
- **The `addRequiredProductsToCartAsync` local function** (L1686) calls `AddToCartAsync` recursively at L1717. In `CartService`, this must call `this.AddToCartAsync()` — not go through any interface indirection.
- **Verify:** `dotnet build` succeeds. All tests pass (both old and new code coexist; nothing calls the new code yet).

### Step 3: Register `CartService` in DI

- **Modify:** `src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs` — add at line ~201
- **Modify:** `src/Tests/Nop.Tests/BaseNopTest.cs` — add at line ~375
- See Section 3 for exact registration syntax.
- **Verify:** `dotnet build` succeeds. All Playwright tests pass (app starts, DI resolves). All unit tests pass.

### Step 4: Update `ShoppingCartService` to delegate to `ICartService`

- **Modify:** `src/Libraries/Nop.Services/Orders/ShoppingCartService.cs`
- Add `ICartService` as a new constructor dependency (dependency #32)
- Replace the **bodies** of the following methods with one-line delegation calls:

| Method | Replacement |
|--------|-------------|
| `AddToCartAsync` | `return await _cartService.AddToCartAsync(...)` |
| `GetShoppingCartAsync` | `return await _cartService.GetShoppingCartAsync(...)` |
| `FindShoppingCartItemInTheCartAsync` | `return await _cartService.FindShoppingCartItemInTheCartAsync(...)` |
| `UpdateShoppingCartItemAsync` | `return await _cartService.UpdateShoppingCartItemAsync(...)` |
| `DeleteShoppingCartItemAsync` (entity) | `await _cartService.DeleteShoppingCartItemAsync(...)` |
| `DeleteShoppingCartItemAsync` (int) | `await _cartService.DeleteShoppingCartItemAsync(...)` |
| `GetShoppingCartItemWarningsAsync` | `return await _cartService.GetShoppingCartItemWarningsAsync(...)` |
| `GetShoppingCartItemAttributeWarningsAsync` | `return await _cartService.GetShoppingCartItemAttributeWarningsAsync(...)` |
| `GetShoppingCartItemGiftCardWarningsAsync` | `return await _cartService.GetShoppingCartItemGiftCardWarningsAsync(...)` |
| `GetRentalProductWarningsAsync` | `return await _cartService.GetRentalProductWarningsAsync(...)` |

- The `IShoppingCartService` interface is **unchanged** — all 22 methods remain. The delegating wrappers preserve backward compatibility for all 30+ consumer classes.
- **DO NOT** remove protected methods yet (`GetStandardWarningsAsync`, `GetQuantityProductWarningsAsync`, `GetRequiredProductWarningsAsync`, `ShoppingCartItemIsEqualAsync`). `MoveItemToCustomWishlistAsync` (L1819) still calls `ShoppingCartItemIsEqualAsync` directly. Leave these as dead code in `ShoppingCartService` for now.
- **Verify:** ALL three harnesses:
  ```bash
  dotnet format --verify-no-changes
  dotnet test
  npx playwright test
  ```
  All must pass. This is the critical step — behavioral equivalence.

### Step 5: Update `ShoppingCartController` to inject `ICartService` directly

- **Modify:** `src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs`
- Add `ICartService` as constructor dependency #38
- Replace `_shoppingCartService` calls with `_cartService` in the steel thread methods:

| Controller method | Line | Call to replace |
|-------------------|------|----------------|
| `SaveItemAsync` | 314 | `AddToCartAsync` |
| `SaveItemAsync` | 321 | `GetShoppingCartAsync` |
| `SaveItemAsync` | 323 | `FindShoppingCartItemInTheCartAsync` |
| `SaveItemAsync` | 333 | `UpdateShoppingCartItemAsync` |
| `SaveItemAsync` | 339 | `DeleteShoppingCartItemAsync` |
| `AddProductToCart_Catalog` | 523 | `GetShoppingCartAsync` |
| `AddProductToCart_Details` | 668 | `GetShoppingCartAsync` |
| `AddProductToCart_Details` | 669 | `FindShoppingCartItemInTheCartAsync` |
| `AddProductToCart_Details` | 673 | `GetShoppingCartItemWarningsAsync` |
| `AddProductToCart_Details` | 688 | `AddToCartAsync` |
| `Cart()` | 1250 | `GetShoppingCartAsync` |
| `UpdateCart()` | 1265 | `GetShoppingCartAsync` |
| `UpdateCart()` | 1299 | `UpdateShoppingCartItemAsync` |
| `UpdateCart()` | 1305 | `GetShoppingCartAsync` |

- Leave non-steel-thread calls (wishlist, checkout attributes, discounts, etc.) on `_shoppingCartService`.
- **Verify:** All Playwright E2E tests pass. All unit tests pass. `dotnet format --verify-no-changes` passes.

### Step 6: Clean up dead code in `ShoppingCartService`

- **Modify:** `src/Libraries/Nop.Services/Orders/ShoppingCartService.cs`
- Remove the method **bodies** of delegated methods (replace with delegation only — already done in Step 4)
- Remove the **protected** methods that were copied to `CartService` and are no longer called internally:
  - `GetStandardWarningsAsync` (L330) — only called by `GetShoppingCartItemWarningsAsync` which now delegates
  - `GetQuantityProductWarningsAsync` (L552) — only called by `GetStandardWarningsAsync`
  - **Keep** `ShoppingCartItemIsEqualAsync` — still used by `MoveItemToCustomWishlistAsync` (L1819)
  - **Keep** `GetRequiredProductWarningsAsync` — still referenced by `UpdateShoppingCartItemAsync`... but that now delegates. Check: if ALL entry points delegate, then the protected methods are dead. Remove them.
  - **Keep** `IsCustomerShoppingCartEmptyAsync` — still used by `DeleteShoppingCartItemAsync`... but that now delegates too. Remove.
- Simplify constructor: remove dependencies exclusively used by removed methods. Be conservative — only remove fields with zero remaining references.
- **Verify:** All three harnesses pass.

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
/// Core cart operations: add, update, remove, query, and item-level validation.
/// </summary>
public partial interface ICartService
{
    Task<IList<string>> AddToCartAsync(
        Customer customer, Product product, ShoppingCartType shoppingCartType,
        int storeId, string attributesXml = null,
        decimal customerEnteredPrice = decimal.Zero,
        DateTime? rentalStartDate = null, DateTime? rentalEndDate = null,
        int quantity = 1, bool addRequiredProducts = true,
        int? customWishlistId = null);

    Task<IList<ShoppingCartItem>> GetShoppingCartAsync(
        Customer customer, ShoppingCartType? shoppingCartType = null,
        int storeId = 0, int? productId = null,
        DateTime? createdFromUtc = null, DateTime? createdToUtc = null,
        int? customWishlistId = null);

    Task<ShoppingCartItem> FindShoppingCartItemInTheCartAsync(
        IList<ShoppingCartItem> shoppingCart, ShoppingCartType shoppingCartType,
        Product product, string attributesXml = "",
        decimal customerEnteredPrice = decimal.Zero,
        DateTime? rentalStartDate = null, DateTime? rentalEndDate = null);

    Task<IList<string>> UpdateShoppingCartItemAsync(
        Customer customer, int shoppingCartItemId, string attributesXml,
        decimal customerEnteredPrice,
        DateTime? rentalStartDate = null, DateTime? rentalEndDate = null,
        int quantity = 1, bool resetCheckoutData = true);

    Task DeleteShoppingCartItemAsync(
        ShoppingCartItem shoppingCartItem,
        bool resetCheckoutData = true,
        bool ensureOnlyActiveCheckoutAttributes = false);

    Task DeleteShoppingCartItemAsync(
        int shoppingCartItemId,
        bool resetCheckoutData = true,
        bool ensureOnlyActiveCheckoutAttributes = false);

    Task<IList<string>> GetShoppingCartItemWarningsAsync(
        Customer customer, ShoppingCartType shoppingCartType,
        Product product, int storeId, string attributesXml,
        decimal customerEnteredPrice,
        DateTime? rentalStartDate, DateTime? rentalEndDate,
        int quantity, bool addRequiredProducts,
        int shoppingCartItemId = 0,
        bool getStandardWarnings = true, bool getAttributeWarnings = true,
        bool getGiftCardWarnings = true, bool getRentalWarnings = true,
        bool getRequiredProductWarnings = true);

    Task<IList<string>> GetShoppingCartItemAttributeWarningsAsync(
        Customer customer, ShoppingCartType shoppingCartType,
        Product product, int quantity, string attributesXml,
        bool ignoreNonCombinableAttributes = false,
        bool ignoreConditionMet = false,
        bool ignoreBundledProducts = false,
        int shoppingCartItemId = 0);

    Task<IList<string>> GetShoppingCartItemGiftCardWarningsAsync(
        ShoppingCartType shoppingCartType,
        Product product, string attributesXml);

    Task<IList<string>> GetRentalProductWarningsAsync(
        Product product,
        DateTime? rentalStartDate, DateTime? rentalEndDate);
}
```

**Design notes:**
- Method signatures match `IShoppingCartService` exactly — one-line delegation.
- `partial` follows nopCommerce convention.
- Includes `GetShoppingCartItemAttributeWarningsAsync`, `GetShoppingCartItemGiftCardWarningsAsync`, and `GetRentalProductWarningsAsync` because they have external callers (8, 1, and 1 respectively per LSP research) and are part of the validation sub-system that moves with `GetShoppingCartItemWarningsAsync`.
- **Excludes:** pricing (`GetUnitPriceAsync`, `GetSubTotalAsync`), cart-level warnings (`GetShoppingCartWarningsAsync`), migration (`MigrateShoppingCartAsync`), state queries (`ShoppingCartRequiresShippingAsync`, etc.), `ClearShoppingCartAsync`. These remain on `IShoppingCartService`.

---

## 3. DI Registration

### Production

**File:** `src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs`
**Location:** Line ~201, immediately before the existing registration:

```csharp
services.AddScoped<ICartService, CartService>();
services.AddScoped<IShoppingCartService, ShoppingCartService>();
```

### Tests

**File:** `src/Tests/Nop.Tests/BaseNopTest.cs`
**Location:** Line ~375, immediately before the existing registration:

```csharp
services.AddTransient<ICartService, CartService>();
services.AddTransient<IShoppingCartService, ShoppingCartService>();
```

**Lifetime:** `Scoped` in production, `Transient` in tests — matching existing patterns.
**Ordering:** `ICartService` must be registered BEFORE `IShoppingCartService` because `ShoppingCartService` depends on `ICartService` (after Step 4).

---

## 4. Migration Plan for Callers

### Phase 1: Zero-change migration via delegation (Step 4)

After Step 4, **no caller changes are needed.** All 30+ consumers of `IShoppingCartService` continue working because `ShoppingCartService` delegates internally to `ICartService`. This covers:

| Layer | Consumer Count | Impact |
|-------|---------------|--------|
| Core Services | 3 (`OrderProcessingService`, `GdprService`, `CustomerRegistrationService`) | None — delegation transparent |
| Public Controllers | 3 | None |
| Admin Controllers | 4 | None |
| View Components | 4 | None |
| Model Factories | 7 | None |
| Plugins | 10 | None |
| Tests | 3 | None |

### Phase 2: Controller direct injection (Step 5)

Only `ShoppingCartController` is updated. It gains `ICartService` and routes steel-thread calls directly. Specifically:

| Method | Lines affected | Calls migrated to `_cartService` |
|--------|---------------|----------------------------------|
| `SaveItemAsync` | 314, 321, 323, 333, 339 | 5 |
| `AddProductToCart_Catalog` | 523 | 1 |
| `AddProductToCart_Details` | 668, 669, 673, 688 | 4 |
| `Cart()` | 1250 | 1 |
| `UpdateCart()` | 1265, 1299, 1305 | 3 |
| **Total** | | **14 call sites** |

### Phase 3: Future (out of scope)

Other callers can optionally migrate to `ICartService` later. The delegation wrappers on `IShoppingCartService` ensure backward compatibility indefinitely.

---

## 5. Risk Areas

| # | Risk | Severity | Harness | Specific Test/Check |
|---|------|----------|---------|---------------------|
| 1 | **Circular DI** — `ShoppingCartService` → `ICartService` → `IShoppingCartService` → loop | Critical | App won't start | Any Playwright test fails at navigation |
| 2 | **Missing DI registration** — `ICartService` not in DI or missing from `BaseNopTest.cs` | Critical | `InvalidOperationException` at startup or test init | Any Playwright test; `dotnet test` |
| 3 | **Method signature mismatch** — `ICartService` signatures diverge from `IShoppingCartService` originals | High | Compiler error | `dotnet build` |
| 4 | **Incomplete constructor in `CartService`** — missing a dependency the copied methods need | High | Compiler error or `NullReferenceException` | `dotnet build` or `add-to-cart.spec.ts` |
| 5 | **Required product recursion** — `addRequiredProductsToCartAsync` calls `AddToCartAsync` recursively (L1717). Must call `this.AddToCartAsync`, not route through `IShoppingCartService` | High | Behavioral regression if test products have required products | `add-to-cart.spec.ts` (latent — current test products have no required products) |
| 6 | **Bidirectional coupling** — `DeleteShoppingCartItemAsync` ↔ `UpdateShoppingCartItemAsync` call each other (L644, L1797). Both must move together to `CartService` | High | Cart update/delete regression | `cart-quantity.spec.ts` (update qty), `view-cart.spec.ts` |
| 7 | **`MoveItemToCustomWishlistAsync` shares `ShoppingCartItemIsEqualAsync`** (L1819) — if we delete this protected method from `ShoppingCartService`, the wishlist method breaks | Medium | Compiler error | `dotnet build` |
| 8 | **Entity events not fired** — `_sciRepository.InsertAsync/DeleteAsync` fire `EntityInsertedEvent/DeletedEvent`. If repository calls change, plugins (Omnisend, Brevo, Facebook Pixel) break silently | Medium | No direct test — plugins subscribe via event handlers | Manual verification: ensure repository calls are unchanged |
| 9 | **Per-request cache coherence** — `GetShoppingCartAsync` uses `IShortTermCacheManager`. If `CartService` and `ShoppingCartService` both cache, stale data possible | Medium | Cart badge shows wrong count | `add-to-cart.spec.ts` badge assertion |
| 10 | **Test DI mismatch** — `BaseNopTest.cs` uses `AddTransient`, production uses `AddScoped`. Missing test registration causes test-only failures | Medium | Unit tests throw `InvalidOperationException` | `dotnet test` |
| 11 | **`dotnet format` violations** — new files don't match EditorConfig | Low | Linter fails | `dotnet format --verify-no-changes` |
| 12 | **Protected virtual methods lost** — `GetStandardWarningsAsync`, `GetQuantityProductWarningsAsync` are `protected virtual` in `ShoppingCartService`. No subclasses exist (verified via LSP), but plugins theoretically could subclass. | Low | No current breakage (0 subclasses) | Manual review |

### Mitigation Strategies

- **Risk 1 (Circular DI):** `CartService` is fully self-contained — copies all needed methods. Does NOT inject `IShoppingCartService`. This is the single most important design constraint.
- **Risk 5 (Recursion):** The local function `addRequiredProductsToCartAsync` at L1686 must call `this.AddToCartAsync()` in `CartService`, not any external interface.
- **Risk 6 (Bidirectional coupling):** Both `DeleteShoppingCartItemAsync` AND `UpdateShoppingCartItemAsync` must be in `CartService`. They cannot be split.
- **Risk 7 (Shared helper):** Keep `ShoppingCartItemIsEqualAsync` in BOTH `ShoppingCartService` (for `MoveItemToCustomWishlistAsync`) and `CartService` (for `FindShoppingCartItemInTheCartAsync`). Duplication is acceptable — it's a pure comparison function.
- **Risk 10 (Test DI):** Step 3 explicitly registers in both `NopStartup.cs` AND `BaseNopTest.cs`.

---

## 6. Verification Strategy

### After Every Step

```bash
dotnet format --verify-no-changes   # Linter
dotnet test                          # 1,073+ unit tests (13 pre-existing failures)
npx playwright test                  # 6 E2E tests
```

### Per-Step Expected Results

| Step | Build | Format | Unit Tests | Playwright |
|------|-------|--------|------------|------------|
| 1 (Interface) | ✅ | ✅ | ✅ No change | ✅ No change |
| 2 (Implementation) | ✅ | ✅ | ✅ No change | ✅ No change |
| 3 (DI Registration) | ✅ | ✅ | ✅ No change | ✅ App starts |
| 4 (Delegation) | ✅ | ✅ | ✅ or fix mocks | ✅ Full flow |
| 5 (Controller) | ✅ | ✅ | ✅ | ✅ Full flow |
| 6 (Cleanup) | ✅ | ✅ | ✅ | ✅ Full flow |

### "Done" Criteria

1. `ICartService` exists with 10 methods covering the add-to-cart steel thread + item-level validation
2. `CartService` implements all 10 methods with extracted logic, fully self-contained
3. `CartService` registered in DI as `Scoped` (production) and `Transient` (tests)
4. `ShoppingCartService` delegates all 10 methods to `ICartService`
5. `ShoppingCartController` injects and uses `ICartService` directly for 14 steel-thread call sites
6. All 6 Playwright E2E tests pass
7. All 1,073+ unit tests pass (same baseline — 13 pre-existing failures)
8. `dotnet format --verify-no-changes` passes
9. No circular dependencies
10. No database schema changes
11. `IShoppingCartService` interface is completely unchanged — backward compatibility for all 30+ consumers
