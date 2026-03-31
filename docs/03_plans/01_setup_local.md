# 01 — Setup Local Environment

> **Duration:** ~15 minutes (first time) | **Branch:** `workshop-base`

---

## Prerequisites

| Tool | Minimum Version | Check |
|------|----------------|-------|
| Docker Desktop | 4.x | `docker --version` |
| .NET SDK | 9.0+ | `dotnet --version` |
| Node.js | 20+ | `node --version` |
| Git | 2.x | `git --version` |
| Claude Code (or equivalent) | Latest | `claude --version` |

---

## Step 1 — Clone and Checkout

```bash
git clone <repo-url> nopcommerce-workshop
cd nopcommerce-workshop
git checkout workshop-base
```

---

## Step 2 — Start Docker Environment

```bash
docker compose up -d
```

This starts:
- **SQL Server 2022** — database with seed data (sample products, categories, customers)
- **nopCommerce application** — ASP.NET Core app connected to SQL Server

### Wait for initialisation

First startup takes ~2 minutes while SQL Server initialises and nopCommerce runs its installer/seed process.

```bash
# Watch logs until you see "Now listening on: http://[::]:80"
docker compose logs -f nopcommerce

# Or poll until ready
until curl -s -o /dev/null -w "%{http_code}" http://localhost:80 | grep -q "200"; do
  echo "Waiting for nopCommerce..."
  sleep 5
done
echo "Ready!"
```

### Verify

| URL | Expected |
|-----|----------|
| http://localhost:80 | Store front page with products |
| http://localhost:80/admin | Admin login page |

---

## Step 3 — Install Playwright

```bash
# Install Node dependencies (includes Playwright)
npm install

# Install browser binaries
npx playwright install --with-deps chromium
```

### Verify Playwright can reach the store

```bash
# Quick check — should output the page title
npx playwright test --list
```

---

## Step 4 — Verify .NET Test Infrastructure

```bash
# Restore NuGet packages
dotnet restore

# Run existing tests (if any)
dotnet test --verbosity minimal
```

If there are no existing tests yet, this is expected — you'll create them in the harness phase.

---

## Step 5 — Configure Playwright Base URL

Create or update `playwright.config.ts` in the repo root:

```typescript
import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests/e2e',
  timeout: 30000,
  retries: 0,
  use: {
    baseURL: 'http://localhost:80',
    headless: true,
    screenshot: 'only-on-failure',
    trace: 'on-first-retry',
  },
});
```

---

## Step 6 — Verify Agent Access

```bash
# Launch agent in the repo directory
cd nopcommerce-workshop
claude

# Test that CLAUDE.md is picked up
> "What are the constraints for this workshop?"
# Should reference: no schema changes, no plugin changes, focus on shopping cart steel thread
```

---

## Step 7 — Create Branch Structure

```bash
git checkout workshop-base

# Phase branches (create from workshop-base)
git checkout -b workshop/harness
git push -u origin workshop/harness

git checkout workshop-base
git checkout -b workshop/research
git push -u origin workshop/research

git checkout workshop-base
git checkout -b workshop/plan
git push -u origin workshop/plan

git checkout workshop-base
git checkout -b workshop/refactor
git push -u origin workshop/refactor

# Return to base
git checkout workshop-base
```

---

## Troubleshooting

### Docker: nopCommerce won't start

```bash
# Check logs for errors
docker compose logs nopcommerce

# Common fix: SQL Server hasn't finished initialising
# Wait 30 seconds and try again
docker compose restart nopcommerce
```

### Docker: Port 80 already in use

```bash
# Find what's using port 80
lsof -i :80

# Option 1: Stop the conflicting service
# Option 2: Change the port in docker-compose.yml
#   ports:
#     - "8080:80"
# Then update playwright.config.ts baseURL to http://localhost:8080
```

### Playwright: Browser not found

```bash
# Reinstall browsers
npx playwright install --with-deps chromium
```

### .NET: SDK version mismatch

```bash
# Check available SDKs
dotnet --list-sdks

# If needed, install .NET 9 SDK from https://dotnet.microsoft.com/download
```

---

## Environment Ready Checklist

- [ ] `docker compose up -d` — containers running
- [ ] http://localhost:80 — store front loads
- [ ] http://localhost:80/admin — admin panel accessible
- [ ] `npx playwright test --list` — Playwright configured
- [ ] `dotnet test` — .NET test runner works
- [ ] `claude --version` — agent tooling available
- [ ] All 5 workshop branches created
- [ ] `CLAUDE.md` present in repo root

---

*Next: [02_build_the_harness.md](02_build_the_harness.md) — Build the safety net before any refactoring*
