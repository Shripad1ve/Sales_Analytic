-- Star-schema style tables (works in SQLite; MySQL notes in docs/SETUP_GUIDE.md)
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    region      TEXT NOT NULL,
    segment     TEXT NOT NULL,
    signup_date TEXT NOT NULL
);
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    category   TEXT NOT NULL,
    unit_price REAL NOT NULL,
    unit_cost  REAL NOT NULL
);
CREATE TABLE orders (
    order_id     INTEGER PRIMARY KEY,
    customer_id  INTEGER NOT NULL REFERENCES customers(customer_id),
    order_date   TEXT NOT NULL,
    discount_pct REAL NOT NULL
);
CREATE TABLE order_items (
    order_id   INTEGER NOT NULL REFERENCES orders(order_id),
    product_id INTEGER NOT NULL REFERENCES products(product_id),
    quantity   INTEGER NOT NULL,
    PRIMARY KEY (order_id, product_id)
);
-- Reporting view: one row per order line with revenue, cost, profit
CREATE VIEW fact_sales AS
SELECT o.order_id, o.order_date, substr(o.order_date,1,7) AS year_month,
       c.customer_id, c.region, c.segment, p.product_id, p.category,
       oi.quantity,
       oi.quantity * p.unit_price * (1 - o.discount_pct) AS revenue,
       oi.quantity * p.unit_cost                         AS cost,
       oi.quantity * p.unit_price * (1 - o.discount_pct) - oi.quantity * p.unit_cost AS profit
FROM order_items oi
JOIN orders    o ON o.order_id    = oi.order_id
JOIN customers c ON c.customer_id = o.customer_id
JOIN products  p ON p.product_id  = oi.product_id;
