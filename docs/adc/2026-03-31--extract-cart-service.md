# ADC: Extract CartService from ShoppingCartService

> **Date:** 2026-03-31
> **Status:** In Progress — Plan complete, implementation pending
> **Steel Thread:** Browse → Product → Add to Cart → View Cart

---

## Decision

Extract a focused `ICartService` / `CartService` from the `ShoppingCartService` god class (1,976 lines, 31 dependencies) in nopCommerce. The new service handles core cart operations for the add-to-cart steel thread only. Everything else stays in `ShoppingCartService`.

## Motivation

`ShoppingCartService` violates single responsibility — it handles validation, pricing, CRUD, migration, queries, and state checks. The 31 constructor dependencies confirm the coupling. Extracting the steel thread methods into a dedicated service demonstrates that brownfield refactoring with AI agents is practical when guided by RPI methodology and structural harnesses.

## Approach

**Methodology:** Decompose-Route-Recompose (RPI) with three fresh context windows:

1. **Research** → agent explores the codebase, produces `research.md`
2. **Plan** → agent reads only `research.md`, produces `plan.md`
3. **Implement** → agent reads only `plan.md`, executes step-by-step with test verification

**Extraction strategy:** Copy-then-delegate. Methods are copied into `CartService`, then `ShoppingCartService` delegates to `ICartService`. This preserves backward compatibility for all existing callers (controller, model factories, plugins).

## Rejected Alternatives

### 1. Move methods directly (breaking change)
Remove methods from `ShoppingCartService` and update all callers to use `ICartService`. **Rejected because:** plugins depend on `IShoppingCartService` — breaking that interface would cascade across the plugin ecosystem. The delegation pattern preserves compatibility.

### 2. Extract validation as a separate service first
Pull the ~700 lines of validation into `ICartValidationService`, then extract cart CRUD separately. **Rejected for workshop scope:** two extractions in one demo is too much. The plan acknowledges this as future work (Seam 1 in research.md).

### 3. Strangler Fig pattern (interface adapter)
Create `ICartService` as a new interface that wraps `IShoppingCartService` with a subset of methods. **Rejected because:** it adds indirection without actually moving code. The god class stays fat.

## Rollback Strategy

If the extraction fails or introduces regressions:

1. `git revert` the implementation commits back to the green baseline
2. The delegation wrappers in `ShoppingCartService` can be removed independently of `CartService`
3. DI registration removal in `NopStartup.cs` is a single-line change
4. No database changes to roll back

## Impact

- **New files:** `ICartService.cs`, `CartService.cs`
- **Modified files:** `ShoppingCartService.cs` (delegation), `NopStartup.cs` (DI), `ShoppingCartController.cs` (direct injection)
- **Plugin compatibility:** Preserved — `IShoppingCartService` still exists with all methods
- **Database:** No schema changes

## Known Risks

| Risk | Severity | Mitigation |
|------|----------|-----------|
| Circular DI (`ShoppingCartService` → `ICartService` → `IShoppingCartService`) | Critical | `CartService` must not depend on `IShoppingCartService` — self-contained for validation |
| Required product recursion breaks | High | Recursive `AddToCartAsync` calls must stay within `CartService` (call `this`, not the interface) |
| Plugin overrides silently stop working | Medium | Keep extracted methods `protected virtual` |
| Entity events not fired | Medium | Verify repository calls are unchanged in the copied methods |

## Phase Artefacts

| Phase | File | Status |
|-------|------|--------|
| Research | [research.md](2026-03-31--extract-cart-service/research.md) | Complete |
| Plan | [plan.md](2026-03-31--extract-cart-service/plan.md) | Complete — 6 incremental steps with verification gates |
| Handoff | [handoff.md](2026-03-31--extract-cart-service/handoff.md) | Complete — agent context for implementation phase |
| Implementation | — | Pending — requires Docker + .NET environment |

## Harness

All harnesses must stay green throughout implementation:

```bash
dotnet format --verify-no-changes   # Linter (physics)
dotnet test                          # Unit tests (physics)
npx playwright test                  # E2E tests (physics)
```

6 Playwright E2E tests cover the steel thread: add-to-cart from catalog, add-to-cart from product detail, view cart with correct details, empty cart state, quantity update with subtotal recalculation, quantity increment via up button.
