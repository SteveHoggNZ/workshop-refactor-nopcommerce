# 05 — Implement with Feedback Loops

> **Duration:** ~30 minutes | **Branch:** `workshop/refactor`
> **Principles:** Physics Thinking + Harness feedback loops (all three principles converge here)

---

## This Is Where It All Comes Together

The agent has never seen the full codebase. It has `plan.md` — an ordered list of steps with specific files. It has the harness — tests that pass against the unmodified code. Now it implements the plan, step by step, using failing tests as its teacher.

This is the demo's climax. Everything before this was setup. The audience should be watching the agent's terminal.

---

## Setup

```bash
git checkout workshop/refactor

# Bring plan.md forward from the plan branch
git checkout workshop/plan -- docs/adc/2026-03-31--extract-cart-service/plan.md

# Bring the harness forward from the harness branch
git checkout workshop/harness -- tests/
git checkout workshop/harness -- playwright.config.ts
git checkout workshop/harness -- .editorconfig
```

Verify the harness is green before the agent starts:

```bash
dotnet format --verify-no-changes && dotnet test && npx playwright test
echo "✅ Harness green — ready for refactoring"
```

Open a **fresh agent session** (new context window).

---

## The Agent Prompt

```
Read docs/adc/2026-03-31--extract-cart-service/plan.md. This contains an ordered
list of refactoring steps for extracting a CartService from the ShoppingCartService
god class in nopCommerce.

Implement the plan step by step. Follow these rules:

1. After EACH step, run the full test suite:
   dotnet format --verify-no-changes
   dotnet test
   npx playwright test

2. Do NOT proceed to the next step until ALL tests pass.

3. If a test fails:
   - Read the full error output
   - Diagnose the root cause
   - Fix the issue
   - Re-run the tests
   - Only proceed when green

4. If the linter reports violations:
   - Read the error message (it tells you exactly what to fix)
   - Apply the fix
   - Re-run dotnet format

5. Commit after each successful step with a descriptive message.

The goal is: all tests green at every step, and cleaner code at the end.
```

---

## The Feedback Loop

This is the core mechanic the audience needs to see:

```
Agent makes change
       ↓
   Run tests
       ↓
  ┌─ Pass? ──→ Commit → Next step
  │
  └─ Fail? ──→ Read error output
                    ↓
              Diagnose cause
                    ↓
               Apply fix
                    ↓
              Run tests again
                    ↓
              (loop until green)
```

The agent is not guessing. It's reading structured feedback — compiler errors, test assertions, linter messages — and responding to specific, actionable information.

---

## The Three "Wow" Moments

Watch for these during implementation. They demonstrate the three principles working together.

### Moment 1 — The Compiler Catches a Type Error

**What happens:** The agent creates the new `ICartService` interface and updates `ShoppingCartService` to implement it. But it misses updating a caller somewhere. The C# compiler refuses to build.

**The agent reads:**
```
error CS0246: The type or interface name 'ICartService' could not be found
  → src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs:47
```

**The agent responds:** Opens the file, adds the missing `using` statement or constructor injection, rebuilds. Green.

**Principle:** Physics Thinking — the compiler is physics, not law. The agent cannot ignore a build failure.

---

### Moment 2 — A Unit Test Catches a Logic Regression

**What happens:** While extracting cart logic into the new service, the agent misses a line that sets the price on the cart item. The unit test catches it.

**The agent reads:**
```
ShoppingCartServiceTests.AddToCart_ShouldCalculateCorrectPrice
  Expected: 29.99
  Actual:   0.00
```

**The agent responds:** Searches for where the price assignment was lost during extraction, adds it back, re-runs. Green.

**Principle:** Harnesses Matter More Than Models — the test failure message told the agent exactly what's wrong. The error output is the remediation instruction.

---

### Moment 3 — Playwright Catches a UI Regression (The Big One)

**What happens:** After updating the controller to use the new `ICartService`, the add-to-cart button stops working. The controller action returns a different response format, or the routing changes subtly.

**The agent reads:**
```
add-to-cart.spec.ts:23
  ✗ cart badge should show 1 item
    Expected: "1"
    Received: "0"

    Waiting for selector '.cart-qty' → timeout
```

**The agent responds:** Traces from the Playwright failure back to the controller, finds the response format difference, fixes it. Re-runs Playwright. Green.

**Principle:** All three together. The Playwright test is physics (can't be ignored). The error message is the teacher (harness > model). And the entire flow — research → plan → implement with feedback — is Decompose-Route-Recompose.

**This is the moment the demo lands.** The agent broke something, a robot caught it, and the agent fixed it — no human intervention.

---

## Facilitation Tips

### What to narrate

As the agent works, narrate what's happening for the audience:

- "Watch — the agent is about to run the tests after that change..."
- "There's the failure. Now watch what it does with the error message..."
- "See how the error output told it exactly where to look? That's the harness teaching the agent."
- "Green again. On to the next step. Every step is verified."

### If the agent gets stuck

It shouldn't — that's the point of good harnesses. But if it loops:

1. Let it try 2-3 times (this itself is instructive for the audience)
2. If stuck after 3 attempts, give it a hint: "The issue is in the DI registration — check that the new service is registered before the controller tries to resolve it"
3. This demonstrates that human oversight is still valuable, but at a much higher level than line-by-line code review

### If the agent succeeds too easily

Also instructive! "Notice that the plan was so specific the implementation was almost mechanical. That's the value of the plan phase — the hard thinking happened there, not here."

---

## Final Verification

After all steps are complete:

```bash
# Full harness suite
dotnet format --verify-no-changes
dotnet test
npx playwright test

# Review the diff
git diff workshop-base..HEAD --stat

# Show the new service
cat src/Libraries/Nop.Services/Orders/ICartService.cs
cat src/Libraries/Nop.Services/Orders/CartService.cs
```

### What "done" looks like

- [ ] All Playwright E2E tests pass
- [ ] All unit tests pass
- [ ] Linter reports no violations
- [ ] New `ICartService` interface exists with clean, focused methods
- [ ] New `CartService` implementation exists
- [ ] `ShoppingCartService` is smaller — responsibilities extracted
- [ ] DI container registers the new service
- [ ] All callers updated to use the new interface where appropriate

---

## Commit the Final State

```bash
git add -A
git commit -m "Refactor complete: CartService extracted from ShoppingCartService god class"
git push origin workshop/refactor
```

---

## Wrap-Up Discussion Points

After the refactoring is complete, use these questions to drive the wrap-up discussion:

1. **"How many lines of code did a human review during this process?"** Zero. The harness did that job. The human reviewed the *plan* — architecture, not code.

2. **"What would have happened without the harness?"** The agent would have produced code that *looked* right but might have subtle regressions. You'd need a human to manually test the cart flow after every change.

3. **"Could you apply this to your codebase?"** Yes — pick a steel thread, build the harness, then let the agent research → plan → implement. The methodology scales; the codebase doesn't matter.

4. **"What's the most valuable artefact from today?"** Not the refactored code — that's the output. The most valuable artefact is `plan.md`. It represents the architectural thinking that guided the implementation. The harness is the second most valuable — it'll keep catching regressions long after the workshop.

5. **"Why three separate context windows?"** Because a 200k-line codebase can't fit. And even if it could, the agent reasons better with less input. Dense summaries > raw code.

---

*This is the final exercise. Return to [README.md](README.md) for the full workshop timeline.*
