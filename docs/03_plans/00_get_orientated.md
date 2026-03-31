# 00 — Get Orientated

> **Duration:** ~10 minutes | **Branch:** `workshop-base`

---

## What You're Looking At

nopCommerce is a 200k+ line open-source e-commerce platform built with ASP.NET Core MVC. It powers over 60,000 stores worldwide. This is not a teaching example — the mess is genuine.

### Architecture Overview

```
Nop.Web                    ← ASP.NET Core MVC frontend (Razor views, jQuery)
  └── Controllers/         ← MVC controllers handle HTTP requests
  └── Views/               ← Razor templates (.cshtml)

Nop.Web.Framework          ← Cross-cutting concerns, DI registration

Nop.Services               ← Business logic (the "god classes" live here)
  └── Orders/              ← ShoppingCartService, OrderProcessingService
  └── Catalog/             ← PriceCalculationService, ProductService

Nop.Core                   ← Domain entities, interfaces
  └── Domain/              ← Entity classes (ShoppingCartItem, Product, etc.)

Nop.Data                   ← Entity Framework data access
  └── Repository pattern   ← IRepository<T> for all entities
```

### The Steel Thread

We'll be working with one end-to-end flow through this codebase:

```
Browse catalogue → View product → Add to cart → View cart
```

This touches every layer — frontend views, controllers, services, data access, and the database. It's the thinnest possible slice that proves the architecture works.

### Why This Flow?

The `ShoppingCartService` in `Nop.Services/Orders/` is a classic "god class." It handles cart management, validation, pricing, attributes, warnings, and more — all in one file. This is a realistic refactoring target that any engineer would recognise.

---

## Verify Your Environment

### 1. Docker is running

```bash
docker compose up -d
```

Wait ~2 minutes, then verify:

```bash
# Store front page
curl -s -o /dev/null -w "%{http_code}" http://localhost:80
# Expected: 200

# Admin panel
curl -s -o /dev/null -w "%{http_code}" http://localhost:80/admin
# Expected: 200 (or 302 redirect to login)
```

Open in a browser:
- **Store front:** http://localhost:80
- **Admin panel:** http://localhost:80/admin
  - Default credentials are in the seed data (typically `admin@yourStore.com` / `admin`)

### 2. Browse the steel thread manually

Walk through the flow you'll be testing and refactoring:

1. Browse to the store front page
2. Click into a product category (e.g., "Computers" → "Desktops")
3. Click on a product
4. Click "Add to cart"
5. Click the cart icon / navigate to the shopping cart page
6. Verify the product appears with correct name, quantity, and price

This is exactly what the Playwright E2E tests will automate.

### 3. Agent tooling

```bash
# Verify agent is available
claude --version

# Verify it can see the codebase
claude "What files are in the src/ directory?"
```

---

## Key Files to Know

Before the workshop begins, familiarise yourself with these entry points:

| File | Role |
|------|------|
| `src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs` | Handles add-to-cart HTTP requests |
| `src/Libraries/Nop.Services/Orders/ShoppingCartService.cs` | The god class — business logic for cart operations |
| `src/Libraries/Nop.Services/Catalog/PriceCalculationService.cs` | Price calculation, discounts, tax |
| `src/Libraries/Nop.Core/Domain/Orders/ShoppingCartItem.cs` | The cart item entity |
| `src/Presentation/Nop.Web/Views/ShoppingCart/` | Razor views for cart pages |
| `docker-compose.yml` | Docker environment for the workshop |
| `CLAUDE.md` | Agent instructions for this project |

You don't need to understand all of these now. The agent will research them in the next phase.

---

## What Happens Next

| Phase | What the agent does | What you observe |
|-------|-------------------|-----------------|
| **Harness** | Builds Playwright E2E + unit tests | Safety net created *before* any changes |
| **Research** | Explores the codebase, produces `research.md` | Agent reads code, you read the summary |
| **Plan** | Reads `research.md`, produces `plan.md` | You review architecture, not code lines |
| **Refactor** | Implements the plan, guided by test feedback | Agent self-corrects when tests fail |

---

*Next: [01_setup_local.md](01_setup_local.md) — Detailed local setup instructions*
