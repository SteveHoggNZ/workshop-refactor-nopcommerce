-- Seed test products for E2E tests (nopCommerce 5.0 schema)

-- Product 1: Test Digital Product 1
IF NOT EXISTS (SELECT 1 FROM Product WHERE Sku = 'TEST-DIG-001')
BEGIN
    INSERT INTO Product (
        Name, ProductTypeId, ParentGroupedProductId, VisibleIndividually,
        ProductTemplateId, VendorId, ShowOnHomepage,
        AllowCustomerReviews, ApprovedRatingSum, NotApprovedRatingSum,
        ApprovedTotalReviews, NotApprovedTotalReviews, SubjectToAcl,
        LimitedToStores, Sku, IsGiftCard, GiftCardTypeId,
        RequireOtherProducts, AutomaticallyAddRequiredProducts,
        IsDownload, DownloadId, UnlimitedDownloads, MaxNumberOfDownloads,
        DownloadActivationTypeId, HasSampleDownload, SampleDownloadId,
        HasUserAgreement, IsRecurring, RecurringCycleLength,
        RecurringCyclePeriodId, RecurringTotalCycles,
        IsRental, RentalPriceLength, RentalPricePeriodId,
        IsShipEnabled, IsFreeShipping, ShipSeparately, AdditionalShippingCharge,
        DeliveryDateId, IsTaxExempt, TaxCategoryId,
        ManageInventoryMethodId, ProductAvailabilityRangeId, UseMultipleWarehouses,
        WarehouseId, StockQuantity, DisplayStockAvailability, DisplayStockQuantity,
        MinStockQuantity, LowStockActivityId, NotifyAdminForQuantityBelow,
        BackorderModeId, AllowBackInStockSubscriptions,
        OrderMinimumQuantity, OrderMaximumQuantity,
        AllowAddingOnlyExistingAttributeCombinations, DisplayAttributeCombinationImagesOnly,
        NotReturnable, DisableBuyButton, DisableWishlistButton,
        AvailableForPreOrder, CallForPrice,
        Price, OldPrice, ProductCost, CustomerEntersPrice,
        MinimumCustomerEnteredPrice, MaximumCustomerEnteredPrice,
        BasepriceEnabled, BasepriceAmount, BasepriceUnitId, BasepriceBaseAmount, BasepriceBaseUnitId,
        MarkAsNew, Weight, Length, Width, Height,
        DisplayOrder, Published, Deleted, CreatedOnUtc, UpdatedOnUtc,
        AgeVerification, MinimumAgeToPurchase,
        ShortDescription, FullDescription
    ) VALUES (
        'Test Digital Product 1', 5, 0, 1,
        1, 0, 0,
        1, 0, 0,
        0, 0, 0,
        0, 'TEST-DIG-001', 0, 0,
        0, 0,
        1, 0, 1, 10,
        0, 0, 0,
        0, 0, 1,
        0, 1,
        0, 0, 0,
        0, 0, 0, 0,
        0, 1, 0,
        0, 0, 0,
        0, 10000, 1, 0,
        0, 0, 1,
        0, 0,
        1, 10000,
        0, 0,
        0, 0, 0,
        0, 0,
        19.99, 0, 0, 0,
        0, 1000,
        0, 0, 0, 0, 0,
        0, 0, 0, 0, 0,
        0, 1, 0, GETUTCDATE(), GETUTCDATE(),
        0, 0,
        'Test Digital Product 1 - digital download', '<p>Test Digital Product 1 - a digital download product for testing</p>'
    );
    PRINT 'Product 1 created';
END
ELSE
    PRINT 'Product 1 already exists';
GO

-- Product 2: Test Digital Product 2
IF NOT EXISTS (SELECT 1 FROM Product WHERE Sku = 'TEST-DIG-002')
BEGIN
    INSERT INTO Product (
        Name, ProductTypeId, ParentGroupedProductId, VisibleIndividually,
        ProductTemplateId, VendorId, ShowOnHomepage,
        AllowCustomerReviews, ApprovedRatingSum, NotApprovedRatingSum,
        ApprovedTotalReviews, NotApprovedTotalReviews, SubjectToAcl,
        LimitedToStores, Sku, IsGiftCard, GiftCardTypeId,
        RequireOtherProducts, AutomaticallyAddRequiredProducts,
        IsDownload, DownloadId, UnlimitedDownloads, MaxNumberOfDownloads,
        DownloadActivationTypeId, HasSampleDownload, SampleDownloadId,
        HasUserAgreement, IsRecurring, RecurringCycleLength,
        RecurringCyclePeriodId, RecurringTotalCycles,
        IsRental, RentalPriceLength, RentalPricePeriodId,
        IsShipEnabled, IsFreeShipping, ShipSeparately, AdditionalShippingCharge,
        DeliveryDateId, IsTaxExempt, TaxCategoryId,
        ManageInventoryMethodId, ProductAvailabilityRangeId, UseMultipleWarehouses,
        WarehouseId, StockQuantity, DisplayStockAvailability, DisplayStockQuantity,
        MinStockQuantity, LowStockActivityId, NotifyAdminForQuantityBelow,
        BackorderModeId, AllowBackInStockSubscriptions,
        OrderMinimumQuantity, OrderMaximumQuantity,
        AllowAddingOnlyExistingAttributeCombinations, DisplayAttributeCombinationImagesOnly,
        NotReturnable, DisableBuyButton, DisableWishlistButton,
        AvailableForPreOrder, CallForPrice,
        Price, OldPrice, ProductCost, CustomerEntersPrice,
        MinimumCustomerEnteredPrice, MaximumCustomerEnteredPrice,
        BasepriceEnabled, BasepriceAmount, BasepriceUnitId, BasepriceBaseAmount, BasepriceBaseUnitId,
        MarkAsNew, Weight, Length, Width, Height,
        DisplayOrder, Published, Deleted, CreatedOnUtc, UpdatedOnUtc,
        AgeVerification, MinimumAgeToPurchase,
        ShortDescription, FullDescription
    ) VALUES (
        'Test Digital Product 2', 5, 0, 1,
        1, 0, 0,
        1, 0, 0,
        0, 0, 0,
        0, 'TEST-DIG-002', 0, 0,
        0, 0,
        1, 0, 1, 10,
        0, 0, 0,
        0, 0, 1,
        0, 1,
        0, 0, 0,
        0, 0, 0, 0,
        0, 1, 0,
        0, 0, 0,
        0, 10000, 1, 0,
        0, 0, 1,
        0, 0,
        1, 10000,
        0, 0,
        0, 0, 0,
        0, 0,
        29.99, 0, 0, 0,
        0, 1000,
        0, 0, 0, 0, 0,
        0, 0, 0, 0, 0,
        0, 1, 0, GETUTCDATE(), GETUTCDATE(),
        0, 0,
        'Test Digital Product 2 - digital download', '<p>Test Digital Product 2 - a digital download product for testing</p>'
    );
    PRINT 'Product 2 created';
END
ELSE
    PRINT 'Product 2 already exists';
GO

-- Map products to category
DECLARE @catId INT = (SELECT Id FROM Category WHERE Name = 'Digital downloads');
DECLARE @prod1Id INT = (SELECT Id FROM Product WHERE Sku = 'TEST-DIG-001');
DECLARE @prod2Id INT = (SELECT Id FROM Product WHERE Sku = 'TEST-DIG-002');

IF @prod1Id IS NOT NULL AND NOT EXISTS (SELECT 1 FROM Product_Category_Mapping WHERE ProductId = @prod1Id AND CategoryId = @catId)
    INSERT INTO Product_Category_Mapping (ProductId, CategoryId, IsFeaturedProduct, DisplayOrder)
    VALUES (@prod1Id, @catId, 0, 0);

IF @prod2Id IS NOT NULL AND NOT EXISTS (SELECT 1 FROM Product_Category_Mapping WHERE ProductId = @prod2Id AND CategoryId = @catId)
    INSERT INTO Product_Category_Mapping (ProductId, CategoryId, IsFeaturedProduct, DisplayOrder)
    VALUES (@prod2Id, @catId, 0, 1);

PRINT 'Category mappings done';
GO

-- Create URL slugs for products
DECLARE @langId INT = (SELECT TOP 1 Id FROM [Language]);
DECLARE @prod1Id2 INT = (SELECT Id FROM Product WHERE Sku = 'TEST-DIG-001');
DECLARE @prod2Id2 INT = (SELECT Id FROM Product WHERE Sku = 'TEST-DIG-002');

IF @prod1Id2 IS NOT NULL AND NOT EXISTS (SELECT 1 FROM UrlRecord WHERE EntityName = 'Product' AND EntityId = @prod1Id2)
    INSERT INTO UrlRecord (EntityId, EntityName, Slug, LanguageId, IsActive)
    VALUES (@prod1Id2, 'Product', 'test-digital-product-1', @langId, 1);

IF @prod2Id2 IS NOT NULL AND NOT EXISTS (SELECT 1 FROM UrlRecord WHERE EntityName = 'Product' AND EntityId = @prod2Id2)
    INSERT INTO UrlRecord (EntityId, EntityName, Slug, LanguageId, IsActive)
    VALUES (@prod2Id2, 'Product', 'test-digital-product-2', @langId, 1);

PRINT 'URL slugs done';
GO

-- Verify
SELECT 'Products:' AS Info, COUNT(*) AS Cnt FROM Product WHERE Deleted = 0;
SELECT 'Mappings:' AS Info, COUNT(*) AS Cnt FROM Product_Category_Mapping;
SELECT 'URLs:' AS Info, COUNT(*) AS Cnt FROM UrlRecord WHERE EntityName IN ('Product', 'Category');
GO
