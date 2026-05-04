-- ============================================================
-- Sari-Sari Store Sales Dashboard
-- Database Schema
-- ============================================================

CREATE DATABASE IF NOT EXISTS sari_sari_store;
USE sari_sari_store;

-- Products table
CREATE TABLE IF NOT EXISTS products (
    product_id   INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    category     VARCHAR(50)  NOT NULL,   -- e.g. Beverages, Snacks, Canned Goods
    unit_price   DECIMAL(8,2) NOT NULL,
    unit         VARCHAR(20)  NOT NULL    -- e.g. piece, pack, bottle, sachet
);

-- Customers table (optional; use walk-in if unknown)
CREATE TABLE IF NOT EXISTS customers (
    customer_id   INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(100) DEFAULT 'Walk-in',
    is_regular    BOOLEAN DEFAULT FALSE
);

-- Transactions (one row = one sale session)
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id   INT AUTO_INCREMENT PRIMARY KEY,
    transaction_date DATE        NOT NULL,
    transaction_time TIME        NOT NULL,
    customer_id      INT,
    payment_method   VARCHAR(20) DEFAULT 'Cash',  -- Cash, GCash, Utang
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- Transaction line items (one row = one product in a sale)
CREATE TABLE IF NOT EXISTS transaction_items (
    item_id        INT AUTO_INCREMENT PRIMARY KEY,
    transaction_id INT            NOT NULL,
    product_id     INT            NOT NULL,
    quantity       INT            NOT NULL,
    unit_price     DECIMAL(8,2)   NOT NULL,   -- price at time of sale
    subtotal       DECIMAL(10,2)  GENERATED ALWAYS AS (quantity * unit_price) STORED,
    FOREIGN KEY (transaction_id) REFERENCES transactions(transaction_id),
    FOREIGN KEY (product_id)     REFERENCES products(product_id)
);

-- Useful view: daily sales summary
CREATE OR REPLACE VIEW daily_sales AS
SELECT
    t.transaction_date,
    COUNT(DISTINCT t.transaction_id)   AS total_transactions,
    SUM(ti.subtotal)                   AS total_revenue,
    SUM(ti.quantity)                   AS total_items_sold
FROM transactions t
JOIN transaction_items ti ON t.transaction_id = ti.transaction_id
GROUP BY t.transaction_date
ORDER BY t.transaction_date;

-- Useful view: product performance
CREATE OR REPLACE VIEW product_performance AS
SELECT
    p.product_name,
    p.category,
    SUM(ti.quantity)    AS total_units_sold,
    SUM(ti.subtotal)    AS total_revenue,
    COUNT(DISTINCT ti.transaction_id) AS times_purchased
FROM transaction_items ti
JOIN products p ON ti.product_id = p.product_id
GROUP BY p.product_id, p.product_name, p.category
ORDER BY total_revenue DESC;
