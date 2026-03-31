import { test, expect } from '@playwright/test';

/**
 * Steel Thread Test 1: Add to Cart from Catalog
 *
 * Tests the simplest add-to-cart path: clicking "Add to cart" on a simple
 * product from the catalog page. Simple products (no required attributes)
 * go through AddProductToCart_Catalog() which uses AJAX.
 *
 * Flow: Store front → Category page → Click "Add to cart" → Verify cart badge updates
 */

test.describe('Add to Cart', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to the store front and wait for it to be ready
    await page.goto('/');
    await page.waitForLoadState('networkidle');
  });

  test('should add a simple product to cart from catalog page', async ({ page }) => {
    // Navigate to a category that has simple products (no required attributes)
    // "Digital downloads" typically contains simple products in nopCommerce seed data
    await page.goto('/digital-downloads');
    await page.waitForLoadState('networkidle');

    // Verify we're on a category page with products
    const productBoxes = page.locator('.product-item');
    await expect(productBoxes.first()).toBeVisible();

    // Get the initial cart quantity from the header badge
    const cartBadge = page.locator('.header-links .cart-qty');
    const initialText = await cartBadge.textContent();
    const initialQty = parseInt(initialText?.match(/\d+/)?.[0] || '0');

    // Click "Add to cart" on the first product
    const firstAddToCart = productBoxes.first().locator('.product-box-add-to-cart-button');
    await expect(firstAddToCart).toBeVisible();

    // Set up a response listener for the AJAX add-to-cart call
    const responsePromise = page.waitForResponse(
      (resp) => resp.url().includes('addproducttocart') && resp.status() === 200
    );

    await firstAddToCart.click();

    // Wait for the AJAX response
    const response = await responsePromise;
    const body = await response.json();
    expect(body.success).toBeTruthy();

    // Verify the cart badge updated — should show at least 1 more item
    await expect(cartBadge).not.toHaveText(initialText!);
    const updatedText = await cartBadge.textContent();
    const updatedQty = parseInt(updatedText?.match(/\d+/)?.[0] || '0');
    expect(updatedQty).toBeGreaterThan(initialQty);
  });

  test('should add a product to cart from product detail page', async ({ page }) => {
    // Navigate to a specific product detail page
    // Use a product that doesn't require attribute selection for the simplest path
    await page.goto('/digital-downloads');
    await page.waitForLoadState('networkidle');

    // Click into the first product to go to its detail page
    const firstProductLink = page.locator('.product-item .product-title a').first();
    await expect(firstProductLink).toBeVisible();
    const productName = await firstProductLink.textContent();
    await firstProductLink.click();
    await page.waitForLoadState('networkidle');

    // We should now be on the product detail page
    const addToCartButton = page.locator('.add-to-cart-button');

    // Get initial cart state
    const cartBadge = page.locator('.header-links .cart-qty');
    const initialText = await cartBadge.textContent();
    const initialQty = parseInt(initialText?.match(/\d+/)?.[0] || '0');

    // Click "Add to cart" on the product detail page
    const responsePromise = page.waitForResponse(
      (resp) => resp.url().includes('addproducttocart') && resp.status() === 200
    );

    await addToCartButton.click();
    await responsePromise;

    // Verify cart badge updated
    await expect(cartBadge).not.toHaveText(initialText!);
    const updatedText = await cartBadge.textContent();
    const updatedQty = parseInt(updatedText?.match(/\d+/)?.[0] || '0');
    expect(updatedQty).toBeGreaterThan(initialQty);
  });
});
