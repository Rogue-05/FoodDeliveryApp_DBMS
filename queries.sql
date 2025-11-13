-- ============================================
-- Food Delivery Application - SQL Queries
-- ============================================
-- This file contains example queries including:
-- - Nested Queries
-- - Join Queries
-- - Aggregate Queries
-- - Complex Business Logic Queries
-- ============================================

-- ============================================
-- NESTED QUERIES
-- ============================================

-- 1. Orders with Customer Names (Subquery in SELECT)
SELECT 
    o.OrderID, 
    o.OrderDateTime, 
    (SELECT Name FROM Customer WHERE CustomerID = o.CustomerID) AS CustomerName,
    o.TotalAmount,
    o.DeliveryStatus
FROM OrderTable o
ORDER BY o.OrderDateTime DESC;

-- 2. Menu Items with Restaurant Names (Subquery in SELECT)
SELECT 
    m.ItemID, 
    m.Name, 
    m.Price,
    m.AvailabilityStatus,
    (SELECT Name FROM Restaurant WHERE RestaurantID = m.RestaurantID) AS RestaurantName
FROM MenuItem m
WHERE m.AvailabilityStatus = 1;

-- 3. Orders with Highest Total Amount (Subquery in WHERE)
SELECT 
    OrderID,
    OrderDateTime,
    TotalAmount,
    (SELECT Name FROM Customer WHERE CustomerID = OrderTable.CustomerID) AS CustomerName
FROM OrderTable
WHERE TotalAmount = (SELECT MAX(TotalAmount) FROM OrderTable);

-- 4. Customers who have placed orders (Subquery with EXISTS)
SELECT 
    CustomerID,
    Name,
    Email,
    PhoneNumber
FROM Customer c
WHERE EXISTS (
    SELECT 1 FROM OrderTable o 
    WHERE o.CustomerID = c.CustomerID
);

-- 5. Restaurants with no menu items (Subquery with NOT EXISTS)
SELECT 
    RestaurantID,
    Name,
    Location,
    Cuisine
FROM Restaurant r
WHERE NOT EXISTS (
    SELECT 1 FROM MenuItem m 
    WHERE m.RestaurantID = r.RestaurantID
);

-- 6. Orders placed by customers in a specific date range (Subquery with IN)
SELECT 
    OrderID,
    OrderDateTime,
    TotalAmount,
    DeliveryStatus
FROM OrderTable
WHERE CustomerID IN (
    SELECT CustomerID 
    FROM Customer 
    WHERE Email LIKE '%@gmail.com'
)
AND OrderDateTime >= '2025-10-01'
AND OrderDateTime < '2025-11-01';

-- ============================================
-- JOIN QUERIES
-- ============================================

-- 7. Complete Order Information with All Related Data (Multiple JOINs)
SELECT 
    o.OrderID,
    o.OrderDateTime,
    c.Name AS CustomerName,
    c.Email AS CustomerEmail,
    r.Name AS RestaurantName,
    r.Location AS RestaurantLocation,
    d.Name AS DeliveryAgentName,
    o.TotalAmount,
    o.PaymentStatus,
    o.DeliveryStatus
FROM OrderTable o
LEFT JOIN Customer c ON o.CustomerID = c.CustomerID
LEFT JOIN Restaurant r ON o.RestaurantID = r.RestaurantID
LEFT JOIN DeliveryAgent d ON o.DeliveryAgentID = d.AgentID
ORDER BY o.OrderDateTime DESC;

-- 8. Order Details with Item Information (INNER JOIN)
SELECT 
    od.OrderID,
    od.Quantity,
    od.SpecialInstructions,
    m.Name AS ItemName,
    m.Description AS ItemDescription,
    m.Price AS UnitPrice,
    (m.Price * od.Quantity) AS ItemTotal
FROM OrderDetails od
INNER JOIN MenuItem m ON od.ItemID = m.ItemID
WHERE od.OrderID = 1
ORDER BY m.Name;

-- 9. Payment Information with Order Details (JOIN)
SELECT 
    p.PaymentID,
    p.PaymentMethod,
    p.Amount,
    p.Status AS PaymentStatus,
    p.TransactionTime,
    o.OrderID,
    o.OrderDateTime,
    c.Name AS CustomerName
FROM Payment p
INNER JOIN OrderTable o ON p.OrderID = o.OrderID
INNER JOIN Customer c ON o.CustomerID = c.CustomerID
ORDER BY p.TransactionTime DESC;

-- 10. Reviews with Customer and Restaurant Information (Multiple JOINs)
SELECT 
    r.ReviewID,
    r.Rating,
    r.Comments,
    r.ReviewDate,
    c.Name AS CustomerName,
    res.Name AS RestaurantName,
    m.Name AS ItemName
FROM Review r
LEFT JOIN Customer c ON r.CustomerID = c.CustomerID
LEFT JOIN Restaurant res ON r.RestaurantID = res.RestaurantID
LEFT JOIN MenuItem m ON r.ItemID = m.ItemID
ORDER BY r.ReviewDate DESC;

-- 11. Delivery Agents with Supervisor Information (Self JOIN)
SELECT 
    a.AgentID,
    a.Name AS AgentName,
    a.PhoneNumber,
    s.Name AS SupervisorName,
    s.PhoneNumber AS SupervisorPhone
FROM DeliveryAgent a
LEFT JOIN DeliveryAgent s ON a.SupervisorID = s.AgentID
ORDER BY a.Name;

-- 12. Menu Items with Restaurant and Availability (JOIN)
SELECT 
    m.ItemID,
    m.Name AS ItemName,
    m.Description,
    m.Price,
    CASE 
        WHEN m.AvailabilityStatus = 1 THEN 'Available'
        ELSE 'Unavailable'
    END AS Availability,
    r.Name AS RestaurantName,
    r.Cuisine
FROM MenuItem m
INNER JOIN Restaurant r ON m.RestaurantID = r.RestaurantID
WHERE m.AvailabilityStatus = 1
ORDER BY r.Name, m.Name;

-- ============================================
-- AGGREGATE QUERIES
-- ============================================

-- 13. Total Revenue by Restaurant (GROUP BY with SUM)
SELECT 
    r.RestaurantID,
    r.Name AS RestaurantName,
    r.Cuisine,
    COUNT(o.OrderID) AS TotalOrders,
    SUM(o.TotalAmount) AS TotalRevenue,
    AVG(o.TotalAmount) AS AverageOrderValue
FROM Restaurant r
LEFT JOIN OrderTable o ON r.RestaurantID = o.RestaurantID
WHERE o.TotalAmount IS NOT NULL
GROUP BY r.RestaurantID, r.Name, r.Cuisine
ORDER BY TotalRevenue DESC;

-- 14. Customer Order Statistics (GROUP BY with Multiple Aggregates)
SELECT 
    c.CustomerID,
    c.Name AS CustomerName,
    c.Email,
    COUNT(o.OrderID) AS TotalOrders,
    SUM(o.TotalAmount) AS TotalSpent,
    AVG(o.TotalAmount) AS AverageOrderValue,
    MIN(o.OrderDateTime) AS FirstOrderDate,
    MAX(o.OrderDateTime) AS LastOrderDate
FROM Customer c
LEFT JOIN OrderTable o ON c.CustomerID = o.CustomerID
GROUP BY c.CustomerID, c.Name, c.Email
HAVING TotalOrders > 0
ORDER BY TotalSpent DESC;

-- 15. Most Popular Menu Items (GROUP BY with SUM and COUNT)
SELECT 
    m.ItemID,
    m.Name AS ItemName,
    m.Price,
    SUM(od.Quantity) AS TotalQuantitySold,
    COUNT(DISTINCT od.OrderID) AS NumberOfOrders,
    SUM(od.Quantity * m.Price) AS TotalRevenue
FROM MenuItem m
INNER JOIN OrderDetails od ON m.ItemID = od.ItemID
GROUP BY m.ItemID, m.Name, m.Price
ORDER BY TotalQuantitySold DESC
LIMIT 10;

-- 16. Restaurant Ratings Summary (GROUP BY with AVG)
SELECT 
    r.RestaurantID,
    r.Name AS RestaurantName,
    COUNT(rev.ReviewID) AS TotalReviews,
    AVG(rev.Rating) AS AverageRating,
    MIN(rev.Rating) AS MinRating,
    MAX(rev.Rating) AS MaxRating
FROM Restaurant r
LEFT JOIN Review rev ON r.RestaurantID = rev.RestaurantID
GROUP BY r.RestaurantID, r.Name
HAVING TotalReviews > 0
ORDER BY AverageRating DESC;

-- 17. Payment Method Statistics (GROUP BY)
SELECT 
    PaymentMethod,
    COUNT(*) AS TransactionCount,
    SUM(Amount) AS TotalAmount,
    AVG(Amount) AS AverageAmount,
    SUM(CASE WHEN Status = 'Successful' THEN Amount ELSE 0 END) AS SuccessfulAmount,
    SUM(CASE WHEN Status = 'Failed' THEN 1 ELSE 0 END) AS FailedCount
FROM Payment
GROUP BY PaymentMethod
ORDER BY TotalAmount DESC;

-- 18. Daily Order Statistics (GROUP BY with DATE)
SELECT 
    DATE(OrderDateTime) AS OrderDate,
    COUNT(*) AS TotalOrders,
    SUM(TotalAmount) AS DailyRevenue,
    AVG(TotalAmount) AS AverageOrderValue,
    COUNT(DISTINCT CustomerID) AS UniqueCustomers
FROM OrderTable
WHERE TotalAmount IS NOT NULL
GROUP BY DATE(OrderDateTime)
ORDER BY OrderDate DESC;

-- 19. Delivery Agent Performance (GROUP BY)
SELECT 
    d.AgentID,
    d.Name AS AgentName,
    COUNT(o.OrderID) AS TotalDeliveries,
    SUM(CASE WHEN o.DeliveryStatus = 'Delivered' THEN 1 ELSE 0 END) AS SuccessfulDeliveries,
    SUM(CASE WHEN o.DeliveryStatus = 'Cancelled' THEN 1 ELSE 0 END) AS CancelledDeliveries
FROM DeliveryAgent d
LEFT JOIN OrderTable o ON d.AgentID = o.DeliveryAgentID
GROUP BY d.AgentID, d.Name
HAVING TotalDeliveries > 0
ORDER BY SuccessfulDeliveries DESC;

-- 20. Order Status Distribution (GROUP BY)
SELECT 
    DeliveryStatus,
    COUNT(*) AS OrderCount,
    SUM(TotalAmount) AS TotalAmount,
    AVG(TotalAmount) AS AverageAmount
FROM OrderTable
WHERE TotalAmount IS NOT NULL
GROUP BY DeliveryStatus
ORDER BY OrderCount DESC;

-- ============================================
-- COMPLEX BUSINESS LOGIC QUERIES
-- ============================================

-- 21. Top Customers by Revenue (Complex Aggregate with JOIN)
SELECT 
    c.CustomerID,
    c.Name AS CustomerName,
    c.Email,
    COUNT(DISTINCT o.OrderID) AS OrderCount,
    SUM(o.TotalAmount) AS TotalSpent,
    AVG(o.TotalAmount) AS AverageOrderValue,
    MAX(o.OrderDateTime) AS LastOrderDate
FROM Customer c
INNER JOIN OrderTable o ON c.CustomerID = o.CustomerID
WHERE o.TotalAmount IS NOT NULL
GROUP BY c.CustomerID, c.Name, c.Email
HAVING TotalSpent > 500
ORDER BY TotalSpent DESC
LIMIT 10;

-- 22. Restaurant Performance with Ratings (Complex JOIN with Aggregate)
SELECT 
    r.RestaurantID,
    r.Name AS RestaurantName,
    r.Cuisine,
    COUNT(DISTINCT o.OrderID) AS TotalOrders,
    SUM(o.TotalAmount) AS TotalRevenue,
    AVG(o.TotalAmount) AS AverageOrderValue,
    (SELECT AVG(Rating) FROM Review WHERE RestaurantID = r.RestaurantID) AS AverageRating,
    (SELECT COUNT(*) FROM Review WHERE RestaurantID = r.RestaurantID) AS ReviewCount
FROM Restaurant r
LEFT JOIN OrderTable o ON r.RestaurantID = o.RestaurantID
GROUP BY r.RestaurantID, r.Name, r.Cuisine
ORDER BY TotalRevenue DESC;

-- 23. Order Items with Calculated Totals (Complex JOIN)
SELECT 
    o.OrderID,
    o.OrderDateTime,
    c.Name AS CustomerName,
    r.Name AS RestaurantName,
    m.Name AS ItemName,
    od.Quantity,
    m.Price AS UnitPrice,
    (od.Quantity * m.Price) AS ItemTotal,
    o.TotalAmount AS OrderTotal
FROM OrderTable o
INNER JOIN Customer c ON o.CustomerID = c.CustomerID
INNER JOIN Restaurant r ON o.RestaurantID = r.RestaurantID
INNER JOIN OrderDetails od ON o.OrderID = od.OrderID
INNER JOIN MenuItem m ON od.ItemID = m.ItemID
WHERE o.OrderID = 1
ORDER BY m.Name;

-- 24. Monthly Sales Report (Date Aggregation)
SELECT 
    YEAR(OrderDateTime) AS Year,
    MONTH(OrderDateTime) AS Month,
    COUNT(*) AS TotalOrders,
    SUM(TotalAmount) AS MonthlyRevenue,
    AVG(TotalAmount) AS AverageOrderValue,
    COUNT(DISTINCT CustomerID) AS UniqueCustomers,
    COUNT(DISTINCT RestaurantID) AS ActiveRestaurants
FROM OrderTable
WHERE TotalAmount IS NOT NULL
GROUP BY YEAR(OrderDateTime), MONTH(OrderDateTime)
ORDER BY Year DESC, Month DESC;

-- 25. Items Never Ordered (NOT EXISTS with Subquery)
SELECT 
    m.ItemID,
    m.Name AS ItemName,
    m.Price,
    r.Name AS RestaurantName
FROM MenuItem m
INNER JOIN Restaurant r ON m.RestaurantID = r.RestaurantID
WHERE NOT EXISTS (
    SELECT 1 FROM OrderDetails od 
    WHERE od.ItemID = m.ItemID
)
ORDER BY r.Name, m.Name;

-- 26. Customers with Multiple Orders (HAVING Clause)
SELECT 
    c.CustomerID,
    c.Name AS CustomerName,
    c.Email,
    COUNT(o.OrderID) AS OrderCount,
    SUM(o.TotalAmount) AS TotalSpent
FROM Customer c
INNER JOIN OrderTable o ON c.CustomerID = o.CustomerID
GROUP BY c.CustomerID, c.Name, c.Email
HAVING OrderCount >= 3
ORDER BY OrderCount DESC, TotalSpent DESC;

-- 27. Payment Status Analysis (CASE with Aggregates)
SELECT 
    o.PaymentStatus,
    COUNT(*) AS OrderCount,
    SUM(o.TotalAmount) AS TotalAmount,
    AVG(o.TotalAmount) AS AverageAmount,
    SUM(CASE WHEN p.Status = 'Successful' THEN o.TotalAmount ELSE 0 END) AS PaidAmount,
    SUM(CASE WHEN p.Status = 'Pending' THEN o.TotalAmount ELSE 0 END) AS PendingAmount
FROM OrderTable o
LEFT JOIN Payment p ON o.OrderID = p.OrderID
WHERE o.TotalAmount IS NOT NULL
GROUP BY o.PaymentStatus
ORDER BY OrderCount DESC;

-- 28. Restaurant Menu Completeness (Complex Aggregate)
SELECT 
    r.RestaurantID,
    r.Name AS RestaurantName,
    COUNT(m.ItemID) AS TotalMenuItems,
    SUM(CASE WHEN m.AvailabilityStatus = 1 THEN 1 ELSE 0 END) AS AvailableItems,
    AVG(m.Price) AS AverageItemPrice,
    MIN(m.Price) AS CheapestItem,
    MAX(m.Price) AS MostExpensiveItem
FROM Restaurant r
LEFT JOIN MenuItem m ON r.RestaurantID = m.RestaurantID
GROUP BY r.RestaurantID, r.Name
ORDER BY TotalMenuItems DESC;

-- 29. Order Completion Rate by Restaurant
SELECT 
    r.RestaurantID,
    r.Name AS RestaurantName,
    COUNT(o.OrderID) AS TotalOrders,
    SUM(CASE WHEN o.DeliveryStatus = 'Delivered' THEN 1 ELSE 0 END) AS DeliveredOrders,
    SUM(CASE WHEN o.DeliveryStatus = 'Cancelled' THEN 1 ELSE 0 END) AS CancelledOrders,
    ROUND(
        (SUM(CASE WHEN o.DeliveryStatus = 'Delivered' THEN 1 ELSE 0 END) * 100.0 / COUNT(o.OrderID)), 
        2
    ) AS CompletionRate
FROM Restaurant r
LEFT JOIN OrderTable o ON r.RestaurantID = o.RestaurantID
GROUP BY r.RestaurantID, r.Name
HAVING TotalOrders > 0
ORDER BY CompletionRate DESC;

-- 30. Customer Lifetime Value Analysis
SELECT 
    c.CustomerID,
    c.Name AS CustomerName,
    c.Email,
    COUNT(DISTINCT o.OrderID) AS TotalOrders,
    SUM(o.TotalAmount) AS LifetimeValue,
    AVG(o.TotalAmount) AS AverageOrderValue,
    DATEDIFF(MAX(o.OrderDateTime), MIN(o.OrderDateTime)) AS CustomerLifespanDays,
    COUNT(DISTINCT o.RestaurantID) AS RestaurantsOrderedFrom
FROM Customer c
INNER JOIN OrderTable o ON c.CustomerID = o.CustomerID
WHERE o.TotalAmount IS NOT NULL
GROUP BY c.CustomerID, c.Name, c.Email
ORDER BY LifetimeValue DESC;

