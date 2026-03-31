import { test, expect } from '@playwright/test';

/**
 * Steel Thread Test 3: Cart Quantity Update
 *
 * Tests that updating the quantity on the cart page recalculates the subtotal.
 * This verifies the full round-trip: UI → Controller → ShoppingCartService → UI.
 *
 * Flow: Add product → Go to cart → Change quantity to 2 → Verify subtotal doubles
 */

test.describe('Cart Quantity Update', () => {
  test('should recalculate subtotal when quantity is updated', async ({ page }) => {
    // Add a product to cart first
    await page.goto('/digital-downloads');
    await page.waitForLoadState('networkidle');

    const firstProduct = page.locator('.product-item').first();
    const responsePromise = page.waitForResponse(
      (resp) => resp.url().includes('addproducttocart') && resp.status() === 200
    );
    await firstProduct.locator('.product-box-add-to-cart-button').click();
    await responsePromise;

    // Navigate to cart
    await page.goto('/cart');
    await page.waitForLoadState('networkidle');

    // Get the initial unit price and subtotal
    const unitPriceEl = page.locator('.product-unit-price').first();
    const subtotalEl = page.locator('.product-subtotal').first();
    const qtyInput = page.locator('.qty-input').first();

    await expect(unitPriceEl).toBeVisible();
    await expect(qtyInput).toBeVisible();

    const initialSubtotalText = await subtotalEl.textContent();

    // Parse the unit price (strip currency symbol and whitespace)
    const unitPriceText = await unitPriceEl.textContent();
    const unitPrice = parseFloat(unitPriceText!.replace(/[^0-9.]/g, ''));

    // Update quantity to 2
    await qtyInput.click({ clickCount: 3 });
    await qtyInput.fill('2');

    // Trigger the update — nopCommerce uses onchange to click the hidden update button
    // But we'll click it explicitly to be sure
    const updateButton = page.locator('#updatecart');
    // The update button is hidden by CSS but functional — use force click or dispatch change
    await qtyInput.dispatchEvent('change');

    // Wait for the page to update (form submission / AJAX)
    await page.waitForLoadState('networkidle');

    // If the page reloaded, re-locate elements
    const updatedSubtotalEl = page.locator('.product-subtotal').first();
    await expect(updatedSubtotalEl).toBeVisible();
    const updatedSubtotalText = await updatedSubtotalEl.textContent();
    const updatedSubtotal = parseFloat(updatedSubtotalText!.replace(/[^0-9.]/g, ''));

    // Verify quantity is now 2
    const updatedQtyInput = page.locator('.qty-input').first();
    const updatedQty = await updatedQtyInput.inputValue();
    expect(parseInt(updatedQty)).toBe(2);

    // Subtotal should be approximately 2x the unit price
    // (using approximate comparison to handle rounding)
    expect(updatedSubtotal).toBeCloseTo(unitPrice * 2, 1);

    // Subtotal should have changed from the initial value
    expect(updatedSubtotalText).not.toBe(initialSubtotalText);
  });

  test('should handle quantity increase via up button', async ({ page }) => {
    // Add a product to cart
    await page.goto('/digital-downloads');
    await page.waitForLoadState('networkidle');

    const firstProduct = page.locator('.product-item').first();
    const responsePromise = page.waitForResponse(
      (resp) => resp.url().includes('addproducttocart') && resp.status() === 200
    );
    await firstProduct.locator('.product-box-add-to-cart-button').click();
    await responsePromise;

    // Navigate to cart
    await page.goto('/cart');
    await page.waitForLoadState('networkidle');

    const qtyInput = page.locator('.qty-input').first();
    await expect(qtyInput).toBeVisible();
    const initialQty = parseInt(await qtyInput.inputValue());

    // Click the quantity "up" button
    // nopCommerce renders a div.quantity.up next to the input
    const qtyUp = page.locator('.quantity.up').first();
    if (await qtyUp.isVisible()) {
      await qtyUp.click();

      // Wait for the auto-update (onchange triggers #updatecart click)
      await page.waitForLoadState('networkidle');

      // Verify quantity increased
      const updatedQty = parseInt(await page.locator('.qty-input').first().inputValue());
      expect(updatedQty).toBe(initialQty + 1);
    }
  });
});
