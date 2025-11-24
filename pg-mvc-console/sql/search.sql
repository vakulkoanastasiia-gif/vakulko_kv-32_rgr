SET search_path = simple_shop, public;

-- ============================================================
-- QUERY 1. Сума замовлення за період + фільтр за мінімальною сумою
-- ------------------------------------------------------------
-- Призначення:
--   - Дати: діапазон (start_date .. end_date)
--   - Гроші: фільтр по мінімальній сумі замовлення (total_cents_min)
--   - JOIN: "order" + customer + order_item
--   - GROUP BY: агрегуємо позиції замовлення
--
-- Параметри, які підставлятиме Python:
--   $1 = start_date (TIMESTAMPTZ)
--   $2 = end_date   (TIMESTAMPTZ)
--   $3 = total_cents_min (INTEGER, в копійках/центах)
--
-- ВАЖЛИВО: total в копійках. Для зручності у виводі поділимо на 100.
-- ============================================================

-- name: query_orders_by_period_and_total
SELECT
    o.order_id,
    c.full_name,
    c.email,
    o.created_at,
    SUM(oi.qty * oi.price_cents)        AS total_cents,
    SUM(oi.qty * oi.price_cents) / 100.0 AS total_currency
FROM "order" o
JOIN customer c    ON c.customer_id = o.customer_id
JOIN order_item oi ON oi.order_id    = o.order_id
WHERE o.created_at BETWEEN $1 AND $2
GROUP BY o.order_id, c.full_name, c.email, o.created_at
HAVING SUM(oi.qty * oi.price_cents) >= $3
ORDER BY total_cents DESC;


-- ============================================================
-- QUERY 2. Активні клієнти з фільтром email LIKE і мінімальною к-стю замовлень
-- ------------------------------------------------------------
-- Призначення:
--   - JOIN: customer + order
--   - Фільтр по email (ILike '%gmail.com%')
--   - Фільтр по кількості замовлень клієнта >= min_orders
--   - Групування по клієнту
--
-- Параметри:
--   $1 = email_mask (TEXT, наприклад '%@gmail.com')
--   $2 = min_orders (INTEGER)
--
-- Булеве поле ми тут не маємо в схемі, але ми можемо вирахувати умовну "has_recent_orders"
--    як (чи робив замовлення за останні N днів), якщо треба буде показати True/False.
--    Це ми додамо в Python-частині при виводі.
-- ============================================================

-- name: query_customers_with_min_orders_and_email
SELECT
    c.customer_id,
    c.full_name,
    c.email,
    COUNT(o.order_id) AS orders_count,
    MIN(o.created_at) AS first_order_at,
    MAX(o.created_at) AS last_order_at
FROM customer c
LEFT JOIN "order" o ON o.customer_id = c.customer_id
WHERE c.email ILIKE $1
GROUP BY c.customer_id, c.full_name, c.email
HAVING COUNT(o.order_id) >= $2
ORDER BY orders_count DESC, last_order_at DESC;


-- ============================================================
-- QUERY 3. Щоденна статистика продажів
-- ------------------------------------------------------------
-- Призначення:
--   - JOIN: order + order_item (+ customer щоб можна було фільтрувати по певному клієнту)
--   - Фільтр по даті замовлення (діапазон)
--   - Групування по дню
--   - Агрегати: total_orders_per_day, total_revenue_cents_per_day, avg_check_cents
--
-- Параметри:
--   $1 = start_date (TIMESTAMPTZ)
--   $2 = end_date   (TIMESTAMPTZ)
--   $3 = min_order_total_cents (INTEGER) - ми рахуємо total кожного замовлення і відкидаємо замовлення дешевші
--
-- Як працює:
--   - Спочатку в CTE рахуємо total вартості кожного замовлення
--   - Потім групуємо по дню тільки ті замовлення, які >= мінімального порогу
-- ============================================================

-- name: query_daily_stats
WITH order_totals AS (
    SELECT
        o.order_id,
        o.created_at,
        o.customer_id,
        SUM(oi.qty * oi.price_cents) AS total_cents
    FROM "order" o
    JOIN order_item oi ON oi.order_id = o.order_id
    WHERE o.created_at BETWEEN $1 AND $2
    GROUP BY o.order_id, o.created_at, o.customer_id
    HAVING SUM(oi.qty * oi.price_cents) >= $3
)
SELECT
    date_trunc('day', ot.created_at)                      AS day,
    COUNT(DISTINCT ot.order_id)                           AS total_orders_per_day,
    SUM(ot.total_cents)                                   AS total_revenue_cents_per_day,
    (SUM(ot.total_cents)::numeric
      / NULLIF(COUNT(DISTINCT ot.order_id),0))            AS avg_check_cents,
    (SUM(ot.total_cents)/100.0)                           AS total_revenue_currency_per_day,
    ((SUM(ot.total_cents)::numeric
      / NULLIF(COUNT(DISTINCT ot.order_id),0))/100.0)     AS avg_check_currency
FROM order_totals ot
GROUP BY date_trunc('day', ot.created_at)
ORDER BY day;
