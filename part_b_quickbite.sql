-- ============================================================================
-- Part B: "QuickBite" Food Delivery Platform — Oracle SQL*Plus (Release 19)
-- Follows ST7086CEM Week 5 Oracle Example (SPOOL, DROP PURGE, DESC, SELECT *)
-- Run via: sqlplus system/oracle@localhost:1521/FREEPDB1 @"part_b_quickbite.sql"
-- ============================================================================
SET LINESIZE 105
SET PAGESIZE 50
SET TAB OFF
SET FEEDBACK ON
SET TRIMOUT ON
SET TRIMSPOOL ON
SET ECHO ON

SPOOL part_b_oracle_spool.lst

-- Delete tables in case they already exist (child tables first)
DROP TABLE FoodOrder PURGE;
DROP TABLE MenuItem PURGE;
DROP TABLE Restaurant PURGE;
DROP TABLE Cuisine PURGE;
DROP TABLE Customer PURGE;

-- Task 1: Create tables with appropriate data types, PKs, FKs, and CHECK constraints
CREATE TABLE Customer (
    customerId   VARCHAR2(10)  NOT NULL,
    name         VARCHAR2(100) NOT NULL,
    emailAddress VARCHAR2(150) NOT NULL UNIQUE,
    CONSTRAINT pk_customer PRIMARY KEY (customerId)
);

CREATE TABLE Cuisine (
    cuisineCode  VARCHAR2(10)  NOT NULL,
    title        VARCHAR2(50)  NOT NULL UNIQUE,
    CONSTRAINT pk_cuisine PRIMARY KEY (cuisineCode)
);

CREATE TABLE Restaurant (
    restaurantId VARCHAR2(10)  NOT NULL,
    name         VARCHAR2(100) NOT NULL,
    cuisineCode  VARCHAR2(10)  NOT NULL,
    CONSTRAINT pk_restaurant PRIMARY KEY (restaurantId),
    CONSTRAINT fk_restaurant_cuisine
        FOREIGN KEY (cuisineCode) REFERENCES Cuisine(cuisineCode)
);

CREATE TABLE MenuItem (
    itemId       VARCHAR2(10)  NOT NULL,
    itemName     VARCHAR2(100) NOT NULL,
    restaurantId VARCHAR2(10)  NOT NULL,
    price        NUMBER(8, 2)  NOT NULL CHECK (price > 0),
    CONSTRAINT pk_menuitem PRIMARY KEY (itemId),
    CONSTRAINT fk_menuitem_restaurant
        FOREIGN KEY (restaurantId) REFERENCES Restaurant(restaurantId)
        ON DELETE CASCADE
);

CREATE TABLE FoodOrder (
    orderId      VARCHAR2(10)  NOT NULL,
    customerId   VARCHAR2(10)  NOT NULL,
    itemId       VARCHAR2(10)  NOT NULL,
    orderDate    DATE          NOT NULL,
    quantity     INTEGER       NOT NULL CHECK (quantity > 0),
    CONSTRAINT pk_foodorder PRIMARY KEY (orderId),
    CONSTRAINT fk_foodorder_customer
        FOREIGN KEY (customerId) REFERENCES Customer(customerId),
    CONSTRAINT fk_foodorder_menuitem
        FOREIGN KEY (itemId) REFERENCES MenuItem(itemId)
);

-- Check the structure of all tables
DESC Customer;
DESC Cuisine;
DESC Restaurant;
DESC MenuItem;
DESC FoodOrder;

-- Insert data into tables (parent tables first)
INSERT INTO Customer VALUES ('cust01', 'Sharma, R',   'rsharma@gmail.com');
INSERT INTO Customer VALUES ('cust02', 'Gurung, P',   'pgurung@outlook.com');
INSERT INTO Customer VALUES ('cust03', 'Thapa, N',    'nthapa@yahoo.com');
INSERT INTO Customer VALUES ('cust04', 'Rai, S',      'srai@gmail.com');
INSERT INTO Customer VALUES ('cust05', 'Karki, B',    'bkarki@hotmail.com');
INSERT INTO Customer VALUES ('cust06', 'Shrestha, M', 'mshrestha@icloud.com');

INSERT INTO Cuisine VALUES ('CU10', 'Italian');
INSERT INTO Cuisine VALUES ('CU11', 'Indian');
INSERT INTO Cuisine VALUES ('CU12', 'Japanese');

INSERT INTO Restaurant VALUES ('R001', 'Bella Roma',   'CU10');
INSERT INTO Restaurant VALUES ('R002', 'Spice Route',  'CU11');
INSERT INTO Restaurant VALUES ('R003', 'Sakura House', 'CU12');
INSERT INTO Restaurant VALUES ('R004', 'Pasta Corner', 'CU10');

INSERT INTO MenuItem VALUES ('M001', 'Margherita Pizza',    'R001', 12.50);
INSERT INTO MenuItem VALUES ('M002', 'Chicken Alfredo',     'R001', 15.00);
INSERT INTO MenuItem VALUES ('M003', 'Butter Chicken',      'R002', 14.00);
INSERT INTO MenuItem VALUES ('M004', 'Paneer Tikka',        'R002', 11.50);
INSERT INTO MenuItem VALUES ('M005', 'Salmon Sushi Set',    'R003', 18.00);
INSERT INTO MenuItem VALUES ('M006', 'Chicken Ramen',       'R003', 13.50);
INSERT INTO MenuItem VALUES ('M007', 'Spaghetti Carbonara', 'R004', 14.50);

INSERT INTO FoodOrder VALUES ('O1001', 'cust01', 'M001', TO_DATE('03-Jan-2024','DD-Mon-YYYY'), 2);
INSERT INTO FoodOrder VALUES ('O1002', 'cust02', 'M003', TO_DATE('05-Jan-2024','DD-Mon-YYYY'), 2);
INSERT INTO FoodOrder VALUES ('O1003', 'cust01', 'M005', TO_DATE('10-Feb-2024','DD-Mon-YYYY'), 1);
INSERT INTO FoodOrder VALUES ('O1004', 'cust03', 'M002', TO_DATE('12-Feb-2024','DD-Mon-YYYY'), 1);
INSERT INTO FoodOrder VALUES ('O1005', 'cust04', 'M007', TO_DATE('15-Mar-2024','DD-Mon-YYYY'), 2);
INSERT INTO FoodOrder VALUES ('O1006', 'cust02', 'M004', TO_DATE('18-Mar-2024','DD-Mon-YYYY'), 3);
INSERT INTO FoodOrder VALUES ('O1007', 'cust05', 'M006', TO_DATE('20-Apr-2024','DD-Mon-YYYY'), 1);
INSERT INTO FoodOrder VALUES ('O1008', 'cust01', 'M007', TO_DATE('22-Apr-2024','DD-Mon-YYYY'), 1);
INSERT INTO FoodOrder VALUES ('O1009', 'cust02', 'M001', TO_DATE('02-May-2024','DD-Mon-YYYY'), 2);
INSERT INTO FoodOrder VALUES ('O1010', 'cust06', 'M005', TO_DATE('10-May-2024','DD-Mon-YYYY'), 1);

COMMIT;

COLUMN customerId FORMAT A10
COLUMN name FORMAT A16
COLUMN emailAddress FORMAT A24
COLUMN cuisineCode FORMAT A11
COLUMN title FORMAT A12
COLUMN restaurantId FORMAT A12
COLUMN itemId FORMAT A8
COLUMN itemName FORMAT A22
COLUMN price FORMAT 990.00
COLUMN orderId FORMAT A8
COLUMN cuisine_title FORMAT A16
COLUMN total_revenue FORMAT 9,990.00
COLUMN customer_name FORMAT A18

-- Check the content of all tables
SELECT * FROM Customer;
SELECT * FROM Cuisine;
SELECT * FROM Restaurant;
SELECT * FROM MenuItem;
SELECT * FROM FoodOrder;

-- Query 1: Menu items ordered by price descending
SELECT itemId, itemName, price
FROM MenuItem
ORDER BY price DESC;

-- Query 2: Distinct customers who ordered from 'Italian' cuisine
SELECT COUNT(DISTINCT fo.customerId) AS distinct_italian_customers
FROM FoodOrder fo
JOIN MenuItem mi  ON fo.itemId = mi.itemId
JOIN Restaurant r ON mi.restaurantId = r.restaurantId
JOIN Cuisine c    ON r.cuisineCode = c.cuisineCode
WHERE c.title = 'Italian';

-- Query 3: Total revenue (price * quantity) per cuisine title
SELECT c.title AS cuisine_title,
       SUM(mi.price * fo.quantity) AS total_revenue
FROM FoodOrder fo
JOIN MenuItem mi  ON fo.itemId = mi.itemId
JOIN Restaurant r ON mi.restaurantId = r.restaurantId
JOIN Cuisine c    ON r.cuisineCode = c.cuisineCode
GROUP BY c.title
ORDER BY total_revenue DESC;

-- Query 4: Customers who ordered from more than one different restaurant
SELECT cu.name AS customer_name
FROM Customer cu
JOIN FoodOrder fo ON cu.customerId = fo.customerId
JOIN MenuItem mi  ON fo.itemId = mi.itemId
GROUP BY cu.customerId, cu.name
HAVING COUNT(DISTINCT mi.restaurantId) > 1
ORDER BY cu.name;

-- Query 5: Item name(s) generating the highest total revenue overall
SELECT mi.itemName,
       SUM(mi.price * fo.quantity) AS total_revenue
FROM FoodOrder fo
JOIN MenuItem mi ON fo.itemId = mi.itemId
GROUP BY mi.itemId, mi.itemName
HAVING SUM(mi.price * fo.quantity) = (
    SELECT MAX(item_rev)
    FROM (
        SELECT SUM(m2.price * f2.quantity) AS item_rev
        FROM FoodOrder f2
        JOIN MenuItem m2 ON f2.itemId = m2.itemId
        GROUP BY m2.itemId
    ) derived_revenues
);

-- Query 6: Cuisine titles where total quantity ordered exceeds 3 units
SELECT c.title AS cuisine_title
FROM FoodOrder fo
JOIN MenuItem mi  ON fo.itemId = mi.itemId
JOIN Restaurant r ON mi.restaurantId = r.restaurantId
JOIN Cuisine c    ON r.cuisineCode = c.cuisineCode
GROUP BY c.cuisineCode, c.title
HAVING SUM(fo.quantity) > 3
ORDER BY SUM(fo.quantity) DESC;

SPOOL OFF;
EXIT;
