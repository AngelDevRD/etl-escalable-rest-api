-- =============================================
-- CREAR BASE DE DATOS
-- =============================================

IF DB_ID('SalesDW') IS NULL
BEGIN
    CREATE DATABASE SalesDW;
END
GO

USE SalesDW;
GO

-- =============================================
-- ELIMINAR TABLAS SI EXISTEN (ORDEN CORRECTO)
-- =============================================

IF OBJECT_ID('OrderDetails', 'U') IS NOT NULL DROP TABLE OrderDetails;
IF OBJECT_ID('Orders', 'U') IS NOT NULL DROP TABLE Orders;
IF OBJECT_ID('ProductsExternal', 'U') IS NOT NULL DROP TABLE ProductsExternal;
IF OBJECT_ID('Products', 'U') IS NOT NULL DROP TABLE Products;
IF OBJECT_ID('Customers', 'U') IS NOT NULL DROP TABLE Customers;
GO

-- =============================================
-- TABLA CUSTOMERS
-- =============================================

CREATE TABLE Customers (
    CustomerID INT PRIMARY KEY,
    FirstName NVARCHAR(100),
    LastName NVARCHAR(100),
    Email NVARCHAR(200),
    Phone NVARCHAR(50),
    Country NVARCHAR(100),
    City NVARCHAR(100)
);
GO

-- =============================================
-- TABLA PRODUCTS
-- =============================================

CREATE TABLE Products (
    ProductID INT PRIMARY KEY,
    ProductName NVARCHAR(200),
    Category NVARCHAR(100),
    Price DECIMAL(10,2),
    Stock INT
);
GO

-- =============================================
-- TABLA ORDERS
-- =============================================

CREATE TABLE Orders (
    OrderID INT PRIMARY KEY,
    CustomerID INT,
    OrderDate DATE,
    TotalAmount DECIMAL(12,2),

    CONSTRAINT FK_Orders_Customers
    FOREIGN KEY (CustomerID)
    REFERENCES Customers(CustomerID)
);
GO

-- =============================================
-- TABLA ORDER DETAILS
-- =============================================

CREATE TABLE OrderDetails (
    OrderDetailID INT IDENTITY(1,1) PRIMARY KEY,
    OrderID INT,
    ProductID INT,
    Quantity INT,
    UnitPrice DECIMAL(10,2),

    CONSTRAINT FK_OrderDetails_Orders
    FOREIGN KEY (OrderID)
    REFERENCES Orders(OrderID),

    CONSTRAINT FK_OrderDetails_Products
    FOREIGN KEY (ProductID)
    REFERENCES Products(ProductID)
);
GO

-- =============================================
-- TABLA PRODUCTS EXTERNAL (API)
-- =============================================

CREATE TABLE ProductsExternal (
    ProductExternalID INT IDENTITY(1,1) PRIMARY KEY,
    Title NVARCHAR(200),
    Price DECIMAL(10,2),
    Category NVARCHAR(100),
    Brand NVARCHAR(100),
    Stock INT,
    Rating FLOAT
);
GO

-- =============================================
-- INDICES PARA RENDIMIENTO
-- =============================================

CREATE INDEX IDX_Orders_CustomerID
ON Orders(CustomerID);

CREATE INDEX IDX_OrderDetails_OrderID
ON OrderDetails(OrderID);

CREATE INDEX IDX_OrderDetails_ProductID
ON OrderDetails(ProductID);
GO

-- =============================================
-- CONSULTA 1: ANALISIS DE VENTAS POR PAIS
-- =============================================

SELECT
    c.Country,
    COUNT(o.OrderID) AS TotalOrders,
    SUM(o.TotalAmount) AS TotalSales
FROM Orders o
JOIN Customers c ON o.CustomerID = c.CustomerID
GROUP BY c.Country
ORDER BY TotalSales DESC;

-- =============================================
-- CONSULTA 2: PRODUCTOS MAS VENDIDOS
-- =============================================

SELECT
    p.ProductName,
    SUM(od.Quantity) AS TotalSold,
    SUM(od.Quantity * od.UnitPrice) AS Revenue
FROM OrderDetails od
JOIN Products p ON od.ProductID = p.ProductID
GROUP BY p.ProductName
ORDER BY Revenue DESC;