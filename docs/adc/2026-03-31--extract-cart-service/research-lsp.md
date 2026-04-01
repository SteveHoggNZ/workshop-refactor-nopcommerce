# Add-to-Cart Steel Thread — LSP-Verified Research

> Produced using LSP document symbols, find-references, type-hierarchy, and grep cross-referencing.
> Complements `research.md` with **precise caller counts and locations** for every steel thread method.

---

## 1. IShoppingCartService Interface Surface

**File:** `src/Libraries/Nop.Services/Orders/IShoppingCartService.cs`
**Total methods:** 22 (from LSP `documentSymbols`)

| Method | Line | Visibility | On Interface? |
|--------|------|-----------|---------------|
| `DeleteShoppingCartItemAsync(ShoppingCartItem, bool, bool)` | 21 | public | Yes |
| `ClearShoppingCartAsync(Customer, int)` | 30 | public | Yes |
| `DeleteShoppingCartItemAsync(int, bool, bool)` | 39 | public | Yes |
| `DeleteExpiredShoppingCartItemsAsync(DateTime)` | 50 | public | Yes |
| `GetProductsRequiringProductAsync(IList, Product)` | 61 | public | Yes |
| `GetShoppingCartAsync(Customer, ...)` | 77 | public | Yes |
| `GetShoppingCartItemAttributeWarningsAsync(...)` | 96 | public | Yes |
| `GetShoppingCartItemGiftCardWarningsAsync(...)` | 116 | public | Yes |
| `GetRentalProductWarningsAsync(...)` | 129 | public | Yes |
| `GetShoppingCartItemWarningsAsync(...)` | 155 | public | Yes |
| `GetShoppingCartWarningsAsync(...)` | 174 | public | Yes |
| `GetUnitPriceAsync(ShoppingCartItem, bool)` | 186 | public | Yes |
| `GetUnitPriceAsync(Product, Customer, Store, ...)` | 205 | public | Yes |
| `GetSubTotalAsync(ShoppingCartItem, bool)` | 224 | public | Yes |
| `FindShoppingCartItemInTheCartAsync(...)` | 241 | public | Yes |
| `AddToCartAsync(...)` | 267 | public | Yes |
| `UpdateShoppingCartItemAsync(...)` | 288 | public | Yes |
| `MoveItemToCustomWishlistAsync(int, int?)` | 300 | public | Yes |
| `MigrateShoppingCartAsync(Customer, Customer, bool)` | 309 | public | Yes |
| `ShoppingCartRequiresShippingAsync(IList)` | 319 | public | Yes |
| `ShoppingCartIsRecurringAsync(IList)` | 329 | public | Yes |
| `GetRecurringCycleInfoAsync(IList)` | 339 | public | Yes |

---

## 2. ShoppingCartService Implementation — Full Symbol Map

**File:** `src/Libraries/Nop.Services/Orders/ShoppingCartService.cs`
**Total symbols:** 62 (31 fields, 1 constructor, 27 methods, 3 settings)

### Fields (31 constructor dependencies)

| Field | Type | Line |
|-------|------|------|
| `_catalogSettings` | `CatalogSettings` | 35 |
| `_aclService` | `IAclService` | 36 |
| `_checkoutAttributeParser` | `IAttributeParser<CheckoutAttribute, CheckoutAttributeValue>` | 37 |
| `_checkoutAttributeService` | `IAttributeService<CheckoutAttribute, CheckoutAttributeValue>` | 38 |
| `_currencyService` | `ICurrencyService` | 39 |
| `_customerService` | `ICustomerService` | 40 |
| `_dateRangeService` | `IDateRangeService` | 41 |
| `_dateTimeHelper` | `IDateTimeHelper` | 42 |
| `_eventPublisher` | `IEventPublisher` | 43 |
| `_genericAttributeService` | `IGenericAttributeService` | 44 |
| `_giftCardService` | `IGiftCardService` | 45 |
| `_httpContextAccessor` | `IHttpContextAccessor` | 46 |
| `_localizationService` | `ILocalizationService` | 47 |
| `_permissionService` | `IPermissionService` | 48 |
| `_priceCalculationService` | `IPriceCalculationService` | 49 |
| `_priceFormatter` | `IPriceFormatter` | 50 |
| `_productAttributeParser` | `IProductAttributeParser` | 51 |
| `_productAttributeService` | `IProductAttributeService` | 52 |
| `_productService` | `IProductService` | 53 |
| `_sciRepository` | `IRepository<ShoppingCartItem>` | 54 |
| `_shippingService` | `IShippingService` | 55 |
| `_shortTermCacheManager` | `IShortTermCacheManager` | 56 |
| `_staticCacheManager` | `IStaticCacheManager` | 57 |
| `_storeContext` | `IStoreContext` | 58 |
| `_storeService` | `IStoreService` | 59 |
| `_storeMappingService` | `IStoreMappingService` | 60 |
| `_urlRecordService` | `IUrlRecordService` | 61 |
| `_workContext` | `IWorkContext` | 62 |
| `_linkGenerator` | `LinkGenerator` | 63 |
| `_orderSettings` | `OrderSettings` | 64 |
| `_shoppingCartSettings` | `ShoppingCartSettings` | 65 |

### Methods by Visibility

**Protected virtual (4):**

| Method | Line | Called By |
|--------|------|-----------|
| `ShoppingCartItemIsEqualAsync` | 153 | `FindShoppingCartItemInTheCartAsync` (L1528), `MoveItemToCustomWishlistAsync` (L1819) |
| `GetRequiredProductWarningsAsync` | 223 | `GetShoppingCartItemWarningsAsync` (L1151), `UpdateShoppingCartItemAsync` (L1791) |
| `GetStandardWarningsAsync` | 330 | `GetShoppingCartItemWarningsAsync` (L1139) |
| `GetQuantityProductWarningsAsync` | 552 | `GetStandardWarningsAsync` (L422, L452, L478, L490) |

**Public virtual (23):** All 22 interface methods + `IsCustomerShoppingCartEmptyAsync` (L204)

**Local function (1):**
| Method | Line | Parent |
|--------|------|--------|
| `addRequiredProductsToCartAsync` | 1686 | `AddToCartAsync` — recursive, calls `AddToCartAsync` at L1717 |

---

## 3. Steel Thread Methods — Complete Cross-Reference

### `AddToCartAsync` — 10 callers

| # | File | Line | Context |
|---|------|------|---------|
| 1 | `ShoppingCartController.cs` | 314 | `SaveItemAsync()` — catalog add helper |
| 2 | `ShoppingCartController.cs` | 688 | `AddProductToCart_Details()` — detail page add |
| 3 | `ShoppingCartController.cs` | 1693 | `AddItemsToCartFromWishlist()` — wishlist→cart |
| 4 | `OrderProcessingService.cs` | 3102 | Re-order flow |
| 5 | `OmnisendService.cs` | 1032 | Plugin: Omnisend cart sync |
| 6 | `ShoppingCartService.cs` | 1717 | **Self-recursive** via `addRequiredProductsToCartAsync` |
| 7 | `ShoppingCartService.cs` | 1863 | `MigrateShoppingCartAsync()` |
| 8–10 | `CheckoutModelFactoryTests.cs` | 72–74 | Unit tests (3 calls) |

### `GetShoppingCartAsync` — 40+ callers

**Controller layer (19 call sites in ShoppingCartController alone):**

| Line | Method |
|------|--------|
| 321 | `SaveItemAsync` |
| 380 | `SaveItemAsync` (wishlist) |
| 442 | `SaveItemAsync` (cart) |
| 523 | `AddProductToCart_Catalog` |
| 668 | `AddProductToCart_Details` |
| 722 | `AddProductToCart_Details` (wishlist) |
| 768 | `AddProductToCart_Details` (cart) |
| 828 | `ProductDetails_AttributeChange` |
| 1047 | `CheckoutAttributeChange` |
| 1250 | `Cart()` |
| 1265 | `UpdateCart()` |
| 1305 | `UpdateCart()` (re-fetch) |
| 1345 | `StartCheckout()` |
| 1392 | `ApplyDiscountCoupon()` |
| 1456 | `ApplyGiftCard()` |
| 1508 | `GetEstimateShipping()` |
| 1537 | `RemoveDiscountCoupon()` |
| 1563 | `RemoveGiftCardCode()` |
| 1585 | `Wishlist()` |

**Other controllers:** `ProductController.cs` (L168)

**View components (4):**
- `OrderSummaryViewComponent.cs` (L37)
- `OrderTotalsViewComponent.cs` (L31)
- `CrossSellProductsViewComponent.cs` (L46)
- `ShoppingCartEstimateShippingViewComponent.cs` (L41)

**Plugins (7):**
- `OmnisendService.cs` (L779, L1008, L1048, L1085, L1149)
- `OmnisendEventsService.cs` (L212, L235)
- `MarketingAutomationManager.cs` (L130)
- `RfqService.cs` (L332)
- `RFQ/EventConsumer.cs` (L191)
- `FacebookPixelService.cs` (L817)

**Services:** `OrderProcessingService.cs` (multiple), `CheckoutModelFactoryTests.cs` (L76)

### `FindShoppingCartItemInTheCartAsync` — 4 callers

| # | File | Line | Context |
|---|------|------|---------|
| 1 | `ShoppingCartController.cs` | 323 | `SaveItemAsync()` — duplicate check |
| 2 | `ShoppingCartController.cs` | 669 | `AddProductToCart_Details()` — duplicate check |
| 3 | `ShoppingCartService.cs` | 1589 | `AddToCartAsync()` — internal duplicate check |
| 4 | `ShoppingCartService.cs` | 1819 | `MoveItemToCustomWishlistAsync()` — used via `ShoppingCartItemIsEqualAsync` |

### `UpdateShoppingCartItemAsync` — 4 callers

| # | File | Line | Context |
|---|------|------|---------|
| 1 | `ShoppingCartController.cs` | 333 | `SaveItemAsync()` — update existing item |
| 2 | `ShoppingCartController.cs` | 1299 | `UpdateCart()` — quantity change |
| 3 | `ShoppingCartController.cs` | 1624 | `UpdateWishlist()` — wishlist qty change |
| 4 | `ShoppingCartService.cs` | 644 | `ClearShoppingCartAsync()` — internal |

### `DeleteShoppingCartItemAsync` — 13 callers

| # | File | Line | Context |
|---|------|------|---------|
| 1 | `ShoppingCartController.cs` | 339 | `SaveItemAsync()` — after merging duplicate |
| 2 | `ShoppingCartController.cs` | 1615 | `UpdateWishlist()` — remove from wishlist |
| 3 | `ShoppingCartController.cs` | 1705 | `AddItemsToCartFromWishlist()` — post-move cleanup |
| 4 | `ShoppingCartController.cs` | 2009 | `DeleteWishlist()` |
| 5 | `Admin/ShoppingCartController.cs` | 76 | Admin: delete cart item by ID |
| 6 | `ShoppingCartService.cs` | 687 | `DeleteShoppingCartItemAsync(int)` overload |
| 7 | `ShoppingCartService.cs` | 707 | `DeleteExpiredShoppingCartItemsAsync()` |
| 8 | `ShoppingCartService.cs` | 1797 | `UpdateShoppingCartItemAsync()` — qty≤0 |
| 9 | `ShoppingCartService.cs` | 1871 | `MigrateShoppingCartAsync()` |
| 10 | `GdprService.cs` | 281 | GDPR: customer data deletion |
| 11 | `RFQ/EventConsumer.cs` | 198 | Plugin: RFQ quote cleanup |
| 12 | `OmnisendService.cs` | 1078 | Plugin: Omnisend (separate method) |
| 13 | `ShoppingCartModelFactoryTests.cs` | 69–70 | Unit tests (2 calls) |

### `GetShoppingCartItemWarningsAsync` — 12 callers

| # | File | Line | Context |
|---|------|------|---------|
| 1 | `ShoppingCartController.cs` | 673 | `AddProductToCart_Details()` — pre-add validation |
| 2 | `CheckoutController.cs` | 393 | Checkout validation |
| 3 | `ShoppingCartModelFactory.cs` | 504 | Cart page item warnings |
| 4 | `ShoppingCartModelFactory.cs` | 646 | Wishlist item warnings |
| 5 | `PayPalCommerceServiceManager.cs` | 1440 | PayPal checkout validation |
| 6 | `OrderProcessingService.cs` | 505 | Order placement validation |
| 7 | `OrderProcessingService.cs` | 1722 | Order update validation |
| 8 | `ShoppingCartService.cs` | 1603 | `AddToCartAsync()` — existing item validation |
| 9 | `ShoppingCartService.cs` | 1620 | `AddToCartAsync()` — new item validation |
| 10 | `ShoppingCartService.cs` | 1771 | `UpdateShoppingCartItemAsync()` |
| 11 | `ShoppingCartService.cs` | 292 | `GetRequiredProductWarningsAsync()` |
| 12 | `ShoppingCartService.cs` | 971 | `GetShoppingCartItemAttributeWarningsAsync()` |

### `GetShoppingCartItemAttributeWarningsAsync` — 8 external callers

| # | File | Line | Context |
|---|------|------|---------|
| 1 | `ProductModelFactory.cs` | 295 | Product page attribute pre-selection |
| 2 | `Admin/ProductController.cs` | 745 | Admin: attribute combination validation |
| 3 | `Admin/ProductController.cs` | 3798 | Admin: attribute combination validation |
| 4 | `Admin/ProductController.cs` | 3957 | Admin: attribute combination validation |
| 5 | `Admin/OrderController.cs` | 1589 | Admin: order edit validation |
| 6 | `Admin/ProductModelFactory.cs` | 2428 | Admin: product model warnings |
| 7 | `RfqAdminController.cs` | 191 | Plugin: RFQ attribute validation |
| 8 | `ProductModelFactoryTests.cs` | 255 | Unit test |

### `GetShoppingCartItemGiftCardWarningsAsync` — 1 external caller

| # | File | Line | Context |
|---|------|------|---------|
| 1 | `Admin/OrderController.cs` | 1590 | Admin: order edit validation |

### `GetRentalProductWarningsAsync` — 1 external caller

| # | File | Line | Context |
|---|------|------|---------|
| 1 | `Admin/OrderController.cs` | 1591 | Admin: order edit validation |

### `GetShoppingCartWarningsAsync` (cart-level, NOT item-level) — 6 external callers

| # | File | Line | Context |
|---|------|------|---------|
| 1 | `ShoppingCartController.cs` | 1353 | `StartCheckout()` |
| 2 | `CheckoutController.cs` | 385 | Checkout flow |
| 3 | `ShoppingCartModelFactory.cs` | 932 | Cart page model |
| 4 | `ShoppingCartModelFactory.cs` | 1034 | Wishlist model |
| 5 | `OrderProcessingService.cs` | 496 | Order placement |
| 6 | `OrderProcessingService.cs` | 1713 | Order update |

---

## 4. IShoppingCartService Consumers — Complete Injection Map

**30+ classes inject `IShoppingCartService`.** Grouped by layer:

### Core Services (3)
| Class | File |
|-------|------|
| `OrderProcessingService` | `src/Libraries/Nop.Services/Orders/OrderProcessingService.cs` |
| `GdprService` | `src/Libraries/Nop.Services/Gdpr/GdprService.cs` |
| `CustomerRegistrationService` | `src/Libraries/Nop.Services/Customers/CustomerRegistrationService.cs` |

### Public Controllers (3)
| Class | File |
|-------|------|
| `ShoppingCartController` | `src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs` |
| `ProductController` | `src/Presentation/Nop.Web/Controllers/ProductController.cs` |
| `CheckoutController` | `src/Presentation/Nop.Web/Controllers/CheckoutController.cs` |

### Admin Controllers (4)
| Class | File |
|-------|------|
| `Admin/CommonController` | `src/Presentation/Nop.Web/Areas/Admin/Controllers/CommonController.cs` |
| `Admin/ProductController` | `src/Presentation/Nop.Web/Areas/Admin/Controllers/ProductController.cs` |
| `Admin/ShoppingCartController` | `src/Presentation/Nop.Web/Areas/Admin/Controllers/ShoppingCartController.cs` |
| `Admin/OrderController` | `src/Presentation/Nop.Web/Areas/Admin/Controllers/OrderController.cs` |

### View Components (4)
| Class | File |
|-------|------|
| `OrderSummaryViewComponent` | `src/Presentation/Nop.Web/Components/OrderSummaryViewComponent.cs` |
| `OrderTotalsViewComponent` | `src/Presentation/Nop.Web/Components/OrderTotalsViewComponent.cs` |
| `CrossSellProductsViewComponent` | `src/Presentation/Nop.Web/Components/CrossSellProductsViewComponent.cs` |
| `ShoppingCartEstimateShippingViewComponent` | `src/Presentation/Nop.Web/Components/ShoppingCartEstimateShippingViewComponent.cs` |

### Model Factories (6)
| Class | File |
|-------|------|
| `ShoppingCartModelFactory` | `src/Presentation/Nop.Web/Factories/ShoppingCartModelFactory.cs` |
| `CheckoutModelFactory` | `src/Presentation/Nop.Web/Factories/CheckoutModelFactory.cs` |
| `ProductModelFactory` | `src/Presentation/Nop.Web/Factories/ProductModelFactory.cs` |
| `CommonModelFactory` | `src/Presentation/Nop.Web/Factories/CommonModelFactory.cs` |
| `Admin/CustomerModelFactory` | `src/Presentation/Nop.Web/Areas/Admin/Factories/CustomerModelFactory.cs` |
| `Admin/ProductModelFactory` | `src/Presentation/Nop.Web/Areas/Admin/Factories/ProductModelFactory.cs` |
| `Admin/ShoppingCartModelFactory` | `src/Presentation/Nop.Web/Areas/Admin/Factories/ShoppingCartModelFactory.cs` |

### Plugins (7)
| Class | File |
|-------|------|
| `OmnisendService` | `src/Plugins/Nop.Plugin.Misc.Omnisend/Services/OmnisendService.cs` |
| `OmnisendEventsService` | `src/Plugins/Nop.Plugin.Misc.Omnisend/Services/OmnisendEventsService.cs` |
| `MarketingAutomationManager` | `src/Plugins/Nop.Plugin.Misc.Brevo/Services/MarketingAutomationManager.cs` |
| `FacebookPixelService` | `src/Plugins/Nop.Plugin.Widgets.FacebookPixel/Services/FacebookPixelService.cs` |
| `CheckMoneyOrderPaymentProcessor` | `src/Plugins/Nop.Plugin.Payments.CheckMoneyOrder/CheckMoneyOrderPaymentProcessor.cs` |
| `FixedByWeightByTotalComputationMethod` | `src/Plugins/Nop.Plugin.Shipping.FixedByWeightByTotal/FixedByWeightByTotalComputationMethod.cs` |
| `AvalaraTaxManager` | `src/Plugins/Nop.Plugin.Tax.Avalara/Services/AvalaraTaxManager.cs` |
| `RfqService` | `src/Plugins/Nop.Plugin.Misc.RFQ/Services/RfqService.cs` |
| `RFQ/EventConsumer` | `src/Plugins/Nop.Plugin.Misc.RFQ/Services/EventConsumer.cs` |
| `RfqAdminController` | `src/Plugins/Nop.Plugin.Misc.RFQ/Controllers/RfqAdminController.cs` |

### Tests (3)
| Class | File |
|-------|------|
| `CheckoutModelFactoryTests` | `src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CheckoutModelFactoryTests.cs` |
| `ShoppingCartModelFactoryTests` | `src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ShoppingCartModelFactoryTests.cs` |
| `OrderTotalCalculationServiceTests` | `src/Tests/Nop.Tests/Nop.Services.Tests/Orders/OrderTotalCalculationServiceTests.cs` |

---

## 5. DI Registration

### Production
**File:** `src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs` (line 201)
```csharp
services.AddScoped<IShoppingCartService, ShoppingCartService>();
```

### Tests
**File:** `src/Tests/Nop.Tests/BaseNopTest.cs` (line 375)
```csharp
services.AddTransient<IShoppingCartService, ShoppingCartService>();
```
Note: Tests use `AddTransient`, production uses `AddScoped`. Any new `ICartService` must be registered in **both** locations with matching patterns.

---

## 6. Type Hierarchy

- **No subclasses** of `ShoppingCartService` exist anywhere in the workspace (verified via grep for `: ShoppingCartService`)
- `IShoppingCartService` has exactly **one implementation**: `ShoppingCartService`
- This means extraction won't break any inheritance chains

---

## 7. Internal Call Graph — Methods That Call Other Methods

This shows which methods inside `ShoppingCartService` call which other methods, critical for determining what must move together.

```
AddToCartAsync (L1549)
├── GetShoppingCartAsync (L1589 — via FindShoppingCartItemInTheCartAsync)
├── FindShoppingCartItemInTheCartAsync (L1589)
│   └── ShoppingCartItemIsEqualAsync (L1528)
├── GetShoppingCartItemWarningsAsync (L1603, L1620)
│   ├── GetStandardWarningsAsync (L1139)
│   │   └── GetQuantityProductWarningsAsync (L422, L452, L478, L490)
│   ├── GetShoppingCartItemAttributeWarningsAsync (L1143)
│   ├── GetShoppingCartItemGiftCardWarningsAsync (L1147)
│   ├── GetRentalProductWarningsAsync (L1155)
│   └── GetRequiredProductWarningsAsync (L1151)
│       └── GetShoppingCartItemWarningsAsync (L292 — recursive)
├── addRequiredProductsToCartAsync (L1686 — local function)
│   └── AddToCartAsync (L1717 — RECURSIVE via this)
└── _sciRepository.InsertAsync / .UpdateAsync (direct DB)

UpdateShoppingCartItemAsync (L1745)
├── GetShoppingCartItemWarningsAsync (L1771)
├── GetRequiredProductWarningsAsync (L1791)
├── DeleteShoppingCartItemAsync (L1797 — when qty ≤ 0)
└── _sciRepository.UpdateAsync (direct DB)

DeleteShoppingCartItemAsync (L586)
├── UpdateShoppingCartItemAsync (L644 — adjusting required product quantities)
├── _sciRepository.DeleteAsync
└── IsCustomerShoppingCartEmptyAsync (L204)

GetShoppingCartAsync (L753)
└── _shortTermCacheManager.GetAsync → LINQ query on _sciRepository.Table

ClearShoppingCartAsync (L656)
├── UpdateShoppingCartItemAsync (L644)  [NOTE: actually calls DeleteShoppingCartItemAsync loop]
└── _eventPublisher.PublishAsync(ClearShoppingCartEvent)

MigrateShoppingCartAsync (L1847)
├── ShoppingCartItemIsEqualAsync (L1819) [via MoveItemToCustomWishlistAsync variant]
├── AddToCartAsync (L1863)
└── DeleteShoppingCartItemAsync (L1871)
```

---

## 8. Observations vs research.md

### New findings from LSP/grep analysis:

1. **`GetShoppingCartItemAttributeWarningsAsync` has 8 external callers** — mostly Admin controllers and model factories. It's on the public interface (L96 of `IShoppingCartService.cs`). The plan must keep this on `IShoppingCartService` or provide it on `ICartService`.

2. **`GetShoppingCartItemGiftCardWarningsAsync` and `GetRentalProductWarningsAsync`** — each has exactly 1 external caller (Admin/OrderController). They're on the public interface. These must remain accessible.

3. **Test DI uses `AddTransient`** not `AddScoped` — `BaseNopTest.cs` line 375. New service registration must be added there too.

4. **`DeleteShoppingCartItemAsync` calls `UpdateShoppingCartItemAsync`** internally (L644, within `ClearShoppingCartAsync`). There's a bidirectional call pattern: `UpdateShoppingCartItemAsync` → `DeleteShoppingCartItemAsync` (when qty≤0) AND `DeleteShoppingCartItemAsync` → `UpdateShoppingCartItemAsync` (adjusting required products). These two methods are tightly coupled.

5. **`GetStandardWarningsAsync` internally calls `GetQuantityProductWarningsAsync`** — the validation sub-methods are not independent; they have internal dependencies.

6. **30+ classes inject `IShoppingCartService`** — confirming that the delegation approach (keeping `IShoppingCartService` as a facade) is essential. Direct migration of all callers is out of scope.

7. **No inheritance** — `ShoppingCartService` has zero subclasses, so extracting methods won't break any override chains. The `protected virtual` methods are only overridable by plugins that would subclass, but none currently do.

8. **`MoveItemToCustomWishlistAsync`** (L1809) also uses `ShoppingCartItemIsEqualAsync` (L1819) — this method outside the steel thread shares a dependency with `FindShoppingCartItemInTheCartAsync`.
