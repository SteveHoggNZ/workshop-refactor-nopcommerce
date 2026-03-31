#!/usr/bin/env python3
"""Seed minimal test data for E2E tests via SQL (nopCommerce 5.0 schema)."""
import subprocess
import sys

def run_sql(sql):
    """Execute SQL via docker exec."""
    cmd = [
        "docker", "exec", "nopcommerce_mssql_server",
        "/opt/mssql-tools18/bin/sqlcmd",
        "-S", "localhost", "-U", "sa", "-P", "nopCommerce_db_password",
        "-C", "-d", "nopcommerce", "-Q", sql
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"SQL ERROR: {result.stderr}")
        return False
    output = result.stdout.strip()
    if output:
        print(output)
    return True

print("=== Seeding test data for E2E tests ===\n")

# 1. Create category
print("1. Creating 'Digital downloads' category...")
run_sql("""
IF NOT EXISTS (SELECT 1 FROM Category WHERE Name = 'Digital downloads')
BEGIN
    INSERT INTO Category (
        Name, Description, CategoryTemplateId, MetaKeywords, MetaDescription, MetaTitle,
        ParentCategoryId, PictureId, PageSize, AllowCustomersToSelectPageSize,
        PageSizeOptions, ShowOnHomepage, SubjectToAcl,
        LimitedToStores, Published, Deleted, DisplayOrder,
        CreatedOnUtc, UpdatedOnUtc, PriceRangeFiltering,
        PriceFrom, PriceTo, ManuallyPriceRange, RestrictFromVendors
    ) VALUES (
        'Digital downloads', 'Digital downloads category', 1, NULL, NULL, NULL,
        0, 0, 6, 1,
        '6, 3, 9', 0, 0,
        0, 1, 0, 10,
        GETUTCDATE(), GETUTCDATE(), 1,
        0, 10000, 0, 0
    );
    PRINT 'Category created';
END
ELSE
    PRINT 'Category already exists';
""")

# 2. Get category ID
print("\n2. Getting category ID...")
run_sql("SELECT Id FROM Category WHERE Name = 'Digital downloads'")

# 3. Create URL slug for category
print("\n3. Creating SEO slug 'digital-downloads'...")
run_sql("""
DECLARE @catId INT = (SELECT Id FROM Category WHERE Name = 'Digital downloads');
DECLARE @langId INT = (SELECT TOP 1 Id FROM [Language]);
IF @catId IS NOT NULL AND NOT EXISTS (
    SELECT 1 FROM UrlRecord WHERE EntityName = 'Category' AND EntityId = @catId AND Slug = 'digital-downloads'
)
BEGIN
    INSERT INTO UrlRecord (EntityId, EntityName, Slug, LanguageId, IsActive)
    VALUES (@catId, 'Category', 'digital-downloads', @langId, 1);
    PRINT 'URL slug created';
END
ELSE
    PRINT 'URL slug already exists or category not found';
""")

# 4. Create two simple digital download products
print("\n4. Creating test products...")
products = [
    ("Test Digital Product 1", "19.99", "TEST-DIG-001"),
    ("Test Digital Product 2", "29.99", "TEST-DIG-002"),
]

for name, price, sku in products:
    run_sql(f"""
IF NOT EXISTS (SELECT 1 FROM Product WHERE Sku = '{sku}')
BEGIN
    INSERT INTO Product (
        Name, ShortDescription, FullDescription, ProductTypeId,
        ParentGroupedProductId, VisibleIndividually, ProductTemplateId,
        VendorId, ShowOnHomepage, MetaKeywords, MetaDescription, MetaTitle,
        AllowCustomerReviews, ApprovedRatingSum, NotApprovedRatingSum,
        ApprovedTotalReviews, NotApprovedTotalReviews, SubjectToAcl,
        LimitedToStores, Sku, ManufacturerPartNumber, Gtin,
        IsGiftCard, GiftCardTypeId, OverriddenGiftCardAmount,
        RequireOtherProducts, RequiredProductIds, AutomaticallyAddRequiredProducts,
        IsDownload, DownloadId, UnlimitedDownloads, MaxNumberOfDownloads,
        DownloadExpirationDays, DownloadActivationTypeId, HasSampleDownload,
        SampleDownloadId, HasUserAgreement, UserAgreementText,
        IsRecurring, RecurringCycleLength, RecurringCyclePeriodId,
        RecurringTotalCycles, IsRental, RentalPriceLength, RentalPricePeriodId,
        IsShipEnabled, IsFreeShipping, ShipSeparately, AdditionalShippingCharge,
        DeliveryDateId, IsTaxExempt, TaxCategoryId,
        ManageInventoryMethodId, ProductAvailabilityRangeId, UseMultipleWarehouses,
        WarehouseId, StockQuantity, DisplayStockAvailability, DisplayStockQuantity,
        MinStockQuantity, LowStockActivityId, NotifyAdminForQuantityBelow,
        BackorderModeId, AllowBackInStockSubscriptions, OrderMinimumQuantity,
        OrderMaximumQuantity, AllowedQuantities, AllowAddingOnlyExistingAttributeCombinations,
        DisplayAttributeCombinationImagesOnly,
        NotReturnable, DisableBuyButton, DisableWishlistButton,
        AvailableForPreOrder, PreOrderAvailabilityStartDateTimeUtc, CallForPrice,
        Price, OldPrice, ProductCost, CustomerEntersPrice,
        MinimumCustomerEnteredPrice, MaximumCustomerEnteredPrice,
        BasepriceEnabled, BasepriceAmount, BasepriceUnitId, BasepriceBaseAmount,
        BasepriceBaseUnitId, MarkAsNew, MarkAsNewStartDateTimeUtc, MarkAsNewEndDateTimeUtc,
        Weight, Length, Width, Height,
        AvailableStartDateTimeUtc, AvailableEndDateTimeUtc,
        DisplayOrder, Published, Deleted, CreatedOnUtc, UpdatedOnUtc,
        AgeVerification, MinimumAgeToPurchase
    ) VALUES (
        '{name}', '{name} - short description',
        '<p>{name} - full description</p>', 5,
        0, 1, 1,
        0, 0, NULL, NULL, NULL,
        1, 0, 0,
        0, 0, 0,
        0, '{sku}', NULL, NULL,
        0, 0, NULL,
        0, NULL, 0,
        1, 0, 1, 10,
        NULL, 0, 0,
        0, 0, NULL,
        0, 1, 0,
        1, 0, 0, 0,
        0, 0, 0, 0,
        0, 1, 0,
        0, 0, 0,
        0, 10000, 1, 0,
        0, 0, 1,
        0, 0, 1,
        10000, NULL, 0,
        0, 0, 0,
        0, NULL, 0,
        {price}, 0, 0, 0,
        0, 1000,
        0, 0, 0, 0,
        0, 0, NULL, NULL,
        0, 0, 0, 0,
        NULL, NULL,
        0, 1, 0, GETUTCDATE(), GETUTCDATE(),
        0, 0
    );
    PRINT '{name} created';
END
ELSE
    PRINT '{name} already exists';
""")

# 5. Map products to category
print("\n5. Mapping products to category...")
run_sql("""
DECLARE @catId INT = (SELECT Id FROM Category WHERE Name = 'Digital downloads');

DECLARE @prodId INT;
DECLARE cur CURSOR FOR
    SELECT Id FROM Product WHERE Sku LIKE 'TEST-DIG-%';

OPEN cur;
FETCH NEXT FROM cur INTO @prodId;
WHILE @@FETCH_STATUS = 0
BEGIN
    IF NOT EXISTS (SELECT 1 FROM Product_Category_Mapping WHERE ProductId = @prodId AND CategoryId = @catId)
    BEGIN
        INSERT INTO Product_Category_Mapping (ProductId, CategoryId, IsFeaturedProduct, DisplayOrder)
        VALUES (@prodId, @catId, 0, 0);
        PRINT CONCAT('Mapped product ', @prodId);
    END
    FETCH NEXT FROM cur INTO @prodId;
END
CLOSE cur;
DEALLOCATE cur;
""")

# 6. Create URL slugs for products
print("\n6. Creating URL slugs for products...")
run_sql("""
DECLARE @langId INT = (SELECT TOP 1 Id FROM [Language]);

DECLARE @prodId INT, @prodSku NVARCHAR(50);
DECLARE cur CURSOR FOR
    SELECT Id, Sku FROM Product WHERE Sku LIKE 'TEST-DIG-%';

OPEN cur;
FETCH NEXT FROM cur INTO @prodId, @prodSku;
WHILE @@FETCH_STATUS = 0
BEGIN
    DECLARE @slug NVARCHAR(MAX);
    IF @prodSku = 'TEST-DIG-001' SET @slug = 'test-digital-product-1';
    IF @prodSku = 'TEST-DIG-002' SET @slug = 'test-digital-product-2';

    IF NOT EXISTS (SELECT 1 FROM UrlRecord WHERE EntityName = 'Product' AND EntityId = @prodId)
    BEGIN
        INSERT INTO UrlRecord (EntityId, EntityName, Slug, LanguageId, IsActive)
        VALUES (@prodId, 'Product', @slug, @langId, 1);
        PRINT CONCAT('Slug created: ', @slug);
    END
    FETCH NEXT FROM cur INTO @prodId, @prodSku;
END
CLOSE cur;
DEALLOCATE cur;
""")

# 7. Verify
print("\n7. Verification...")
run_sql("SELECT Id, Name, Published FROM Category WHERE Deleted = 0")
run_sql("SELECT Id, Name, Price, Published FROM Product WHERE Deleted = 0")
run_sql("SELECT Slug, EntityName, EntityId FROM UrlRecord ORDER BY EntityName, EntityId")
run_sql("SELECT pc.ProductId, pc.CategoryId FROM Product_Category_Mapping pc")

print("\n=== Done! ===")
