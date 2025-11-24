-- TEST DATA GENERATOR FOR COURSE PROJECT (RGR)
-- Works on a clean database after schema_rgr.sql
-- Populates: product, customer, "order", order_item
-- Prints summary statistics at the end

SET search_path = simple_shop, public;

------------------------------------------------------------
-- 0. MASS INSERT PARAMETERS
--    You can adjust these values before execution
------------------------------------------------------------
WITH params AS (
    SELECT
        20  ::int AS products_count,
        100 ::int AS customers_count,
        100 ::int AS target_orders -- total number of orders to generate
)
SELECT 1;  -- dummy select to avoid "CTE not used" warning


------------------------------------------------------------
-- 1. PRODUCT GENERATION
--    Creates N unique products with random prices
------------------------------------------------------------
WITH product_params AS (
    SELECT 20::int AS products_count
),
gen_products AS (
    SELECT
        'Product_' || gs::text AS name,
        (
            10000
            + floor(random() * (500000 - 10000))::int
        ) AS price_cents  -- price in cents: 100.00 .. 5000.00 UAH
    FROM product_params p
    CROSS JOIN generate_series(
        1,
        (SELECT products_count FROM product_params)
    ) AS gs
)
INSERT INTO simple_shop.product (name, price_cents)
SELECT gp.name, gp.price_cents
FROM gen_products gp;


------------------------------------------------------------
-- 2. CUSTOMER GENERATION
--    Creates customers_count entries with unique emails
------------------------------------------------------------
WITH customer_params AS (
    SELECT 100::int AS customers_count
),
gen_customers AS (
    SELECT
        'User_' || gs::text AS full_name,
        lower(
            substr(md5(random()::text),1,8)
            || '_' || gs::text
            || '@example.com'
        ) AS email
    FROM customer_params p
    CROSS JOIN generate_series(
        1,
        (SELECT customers_count FROM customer_params)
    ) AS gs
)
INSERT INTO simple_shop.customer (full_name, email)
SELECT gc.full_name, gc.email
FROM gen_customers gc;


------------------------------------------------------------
-- 3. ORDER GENERATION
--    Logic:
--    - Take all customers
--    - Assign 1..3 random orders per customer
--    - Limit the total to approximately target_orders
--    This prevents "all orders belong to one customer"
------------------------------------------------------------
WITH order_target AS (
    SELECT 100::int AS target_orders
),

random_customers AS (
    SELECT customer_id
    FROM simple_shop.customer
    ORDER BY random()
),

gen_orders AS (
    SELECT
        c.customer_id,
        now() - (random() * interval '365 days') AS created_at
    FROM random_customers c
    CROSS JOIN generate_series(
        1,
        (1 + floor(random()*3))::int   -- each customer gets 1..3 orders
    ) AS g
),
limited_orders AS (
    SELECT *
    FROM gen_orders
    LIMIT (SELECT target_orders FROM order_target)
)
INSERT INTO simple_shop."order"(customer_id, created_at)
SELECT customer_id, created_at
FROM limited_orders;


------------------------------------------------------------
-- 4. ORDER ITEMS GENERATION
--    For each order:
--    - 1..3 product items
--    - random product from product table
--    - quantity between 1 and 5
--    - price_cents copied from product.price_cents
--
--    This creates realistic order receipts (with totals)
------------------------------------------------------------
WITH item_params AS (
    SELECT 3::int AS items_per_order
),

all_orders AS (
    SELECT order_id
    FROM simple_shop."order"
),

all_products AS (
    SELECT product_id, price_cents
    FROM simple_shop.product
),

expanded AS (
    SELECT
        o.order_id,
        (
            SELECT ap.product_id
            FROM all_products ap
            ORDER BY random()
            LIMIT 1
        ) AS product_id,
        (1 + floor(random()*5))::int AS qty
    FROM all_orders o
    CROSS JOIN LATERAL generate_series(
        1,
        (SELECT 1 + floor(random() * items_per_order)::int FROM item_params)
    ) AS g
),

priced AS (
    SELECT
        e.order_id,
        e.product_id,
        e.qty,
        p.price_cents
    FROM expanded e
    JOIN simple_shop.product p ON p.product_id = e.product_id
)

INSERT INTO simple_shop.order_item(order_id, product_id, qty, price_cents)
SELECT
    pr.order_id,
    pr.product_id,
    pr.qty,
    pr.price_cents
FROM priced pr
ON CONFLICT (order_id, product_id) DO NOTHING;


------------------------------------------------------------
-- 5. FINAL SUMMARY (for report)
------------------------------------------------------------
SELECT
  (SELECT COUNT(*) FROM simple_shop.product)     AS products,
  (SELECT COUNT(*) FROM simple_shop.customer)    AS customers,
  (SELECT COUNT(*) FROM simple_shop."order")     AS orders,
  (SELECT COUNT(*) FROM simple_shop.order_item)  AS items;
