Here's a comparison of the two plans:

## What they share

Both plans follow the same **6-step structure** (Interface → Implementation → DI Registration → Delegation → Controller update → Cleanup) and the same verification strategy (`dotnet format`, `dotnet test`, `npx playwright test` after every step). Both correctly identify the circular DI risk as the #1 concern and agree that `CartService` must be fully self-contained.

## Key differences

### 1. Research basis & confidence level

- **plan.md** was produced from `research.md` — manual/grep-based analysis. It hedges in several places (e.g., "likely" for `ShoppingCartModelFactory` as a caller).
- **plan-lsp.md** was produced from `research-lsp.md` — LSP-verified caller counts. It states precise numbers (e.g., `AddToCartAsync` has 10 callers, `GetShoppingCartAsync` has 40+, `GetShoppingCartItemAttributeWarningsAsync` has 8 external callers).

### 2. Interface surface area

| | plan.md | plan-lsp.md |
|---|---------|-------------|
| **Methods on `ICartService`** | 6 | **10** |
| Extra methods | — | `DeleteShoppingCartItemAsync(int)` overload, `GetShoppingCartItemAttributeWarningsAsync`, `GetShoppingCartItemGiftCardWarningsAsync`, `GetRentalProductWarningsAsync` |

**plan-lsp.md** exposes the sub-validator methods on `ICartService` because LSP research revealed they have external callers (8, 1, and 1 respectively). **plan.md** treats them as internal and doesn't surface them on the interface.

### 3. Methods copied to `CartService`

**plan-lsp.md** explicitly adds `IsCustomerShoppingCartEmptyAsync` (used inside `DeleteShoppingCartItemAsync`) and the `DeleteShoppingCartItemAsync(int)` thin wrapper. **plan.md** omits both.

### 4. Bidirectional coupling discovery

**plan-lsp.md** (Risk #6) explicitly calls out the `DeleteShoppingCartItemAsync` ↔ `UpdateShoppingCartItemAsync` bidirectional call relationship and mandates both must move together. **plan.md** includes both methods but doesn't flag this coupling as a risk.

### 5. `MoveItemToCustomWishlistAsync` shared helper

**plan-lsp.md** (Risk #7) identifies that `ShoppingCartItemIsEqualAsync` is also used by `MoveItemToCustomWishlistAsync` (staying in `ShoppingCartService`), so it must be **duplicated** in both classes. **plan.md** is vague on this — it mentions the helper should be copied but doesn't address the remaining caller.

### 6. Test DI registration

**plan-lsp.md** Step 3 explicitly includes modifying BaseNopTest.cs with `AddTransient<ICartService, CartService>()`. **plan.md** doesn't mention test DI registration at all — a gap that would cause unit test failures.

### 7. Controller call site precision

**plan-lsp.md** lists exactly **14 call sites** in `ShoppingCartController` with specific line numbers and method names (e.g., `SaveItemAsync` at L314, L321, etc.). **plan.md** is less precise, referencing methods like `AddProductToCart_Catalog()` and `AddProductToCart_Details()` by name without exact line counts.

### 8. Caller migration table

**plan-lsp.md** Section 4 includes a breakdown of all 30+ consumers by layer (3 core services, 3 public controllers, 4 admin controllers, 4 view components, 7 model factories, 10 plugins, 3 tests). **plan.md** has a simpler table with 4 entries.

### 9. Risk register

| | plan.md | plan-lsp.md |
|---|---------|-------------|
| **Risks identified** | 10 | **12** |
| Unique to plan-lsp.md | — | Bidirectional coupling (#6), shared helper breakage (#7), test DI mismatch (#10) |

### 10. Done criteria

**plan.md**: 10 criteria, interface has 6 methods.
**plan-lsp.md**: 11 criteria, interface has 10 methods, adds "unchanged `IShoppingCartService` interface" as an explicit criterion and "14 steel-thread call sites" for the controller.

## Summary

**plan-lsp.md** is the more thorough and precise plan. It closes several gaps in **plan.md**: the missing test DI registration, the shared helper duplication strategy, the bidirectional coupling risk, and the sub-validator methods that have external callers. If you're implementing, **plan-lsp.md** is the safer choice — it has fewer blind spots that would surface as surprises during implementation.