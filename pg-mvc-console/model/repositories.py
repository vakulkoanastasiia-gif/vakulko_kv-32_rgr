from typing import List, Tuple, Any, Optional, Dict
import psycopg.errors as pgerr
from db import tx
import time


############################
# Helpers
############################

def fetch_all(query: str, params: tuple = ()) -> List[tuple]:
    with tx() as cur:
        cur.execute("SET search_path = simple_shop, public;")
        cur.execute(query, params)
        return cur.fetchall()


def execute_returning(query: str, params: tuple = ()) -> Optional[tuple]:
    """
    Виконує INSERT/UPDATE/DELETE з RETURNING і повертає перший рядок або None.
    Ловить FK та UNIQUE помилки і повертає словесне пояснення (у вигляді винятку ValueError).
    Контролер потім покаже це користувачу.
    """
    try:
        with tx() as cur:
            cur.execute("SET search_path = simple_shop, public;")
            cur.execute(query, params)
            return cur.fetchone()
    except pgerr.UniqueViolation:
        raise ValueError("Порушено унікальність (наприклад, email вже існує).")
    except pgerr.ForeignKeyViolation:
        raise ValueError("Порушено цілісність зовнішнього ключа (немає пов'язаного запису або існують залежні записи).")
    except pgerr.CheckViolation:
        raise ValueError("CHECK-обмеження не виконано (наприклад, qty > 0 або ціна >= 0).")
    except pgerr.NotNullViolation:
        raise ValueError("NOT NULL поле не може бути пустим.")
    except Exception as e:
        # Будь-яку іншу помилку теж загортаємо, щоб не друкувати сирий traceback користувачу.
        raise ValueError(f"Помилка БД: {e}")


def execute_no_return(query: str, params: tuple = ()) -> int:
    """
    Виконує UPDATE/DELETE без RETURNING.
    Повертає кількість змінених рядків.
    """
    try:
        with tx() as cur:
            cur.execute("SET search_path = simple_shop, public;")
            cur.execute(query, params)
            return cur.rowcount
    except pgerr.ForeignKeyViolation:
        raise ValueError("Операція заборонена зовнішнім ключем (є залежні рядки).")
    except Exception as e:
        raise ValueError(f"Помилка БД: {e}")


############################
# CUSTOMER
############################

def list_customers(limit: int = 20) -> List[tuple]:
    return fetch_all(
        """
        SELECT customer_id, full_name, email
        FROM customer
        ORDER BY customer_id
        LIMIT %s;
        """,
        (limit,)
    )


def create_customer(full_name: str, email: str) -> tuple:
    return execute_returning(
        """
        INSERT INTO customer(full_name, email)
        VALUES (%s, %s)
        RETURNING customer_id, full_name, email;
        """,
        (full_name, email)
    )


def update_customer(customer_id: int, full_name: str, email: str) -> tuple:
    return execute_returning(
        """
        UPDATE customer
        SET full_name = %s,
            email     = %s
        WHERE customer_id = %s
        RETURNING customer_id, full_name, email;
        """,
        (full_name, email, customer_id)
    )


def delete_customer(customer_id: int) -> int:
    # якщо є замовлення - повинна впасти ForeignKeyViolation -> ми її перехоплюємо як ValueError
    return execute_no_return(
        """
        DELETE FROM customer
        WHERE customer_id = %s;
        """,
        (customer_id,)
    )


############################
# PRODUCT
############################

def list_products(limit: int = 20) -> List[tuple]:
    return fetch_all(
        """
        SELECT product_id, name, price_cents
        FROM product
        ORDER BY product_id
        LIMIT %s;
        """,
        (limit,)
    )


def create_product(name: str, price_cents: int) -> tuple:
    return execute_returning(
        """
        INSERT INTO product(name, price_cents)
        VALUES (%s, %s)
        RETURNING product_id, name, price_cents;
        """,
        (name, price_cents)
    )


def update_product(product_id: int, name: str, price_cents: int) -> tuple:
    return execute_returning(
        """
        UPDATE product
        SET name = %s,
            price_cents = %s
        WHERE product_id = %s
        RETURNING product_id, name, price_cents;
        """,
        (name, price_cents, product_id)
    )


def delete_product(product_id: int) -> int:
    # якщо існують order_item з цим product_id -> RESTRICT викине ForeignKeyViolation
    return execute_no_return(
        """
        DELETE FROM product
        WHERE product_id = %s;
        """,
        (product_id,)
    )


############################
# ORDER (таблиця "order")
############################

def list_orders(limit: int = 20) -> List[tuple]:
    return fetch_all(
        """
        SELECT o.order_id,
               o.customer_id,
               c.full_name,
               o.created_at
        FROM "order" o
        JOIN customer c ON c.customer_id = o.customer_id
        ORDER BY o.order_id
        LIMIT %s;
        """,
        (limit,)
    )


def create_order(customer_id: int, created_at) -> tuple:
    # created_at може бути python datetime або ми довіряємо now() якщо None
    if created_at is None:
        return execute_returning(
            """
            INSERT INTO "order"(customer_id)
            VALUES (%s)
            RETURNING order_id, customer_id, created_at;
            """,
            (customer_id,)
        )
    else:
        return execute_returning(
            """
            INSERT INTO "order"(customer_id, created_at)
            VALUES (%s, %s)
            RETURNING order_id, customer_id, created_at;
            """,
            (customer_id, created_at)
        )


def delete_order(order_id: int) -> int:
    # якщо є order_item -> RESTRICT не дасть видалити
    return execute_no_return(
        """
        DELETE FROM "order"
        WHERE order_id = %s;
        """,
        (order_id,)
    )


############################
# ORDER_ITEM
############################

def list_order_items(limit: int = 20) -> List[tuple]:
    return fetch_all(
        """
        SELECT oi.order_item_id,
               oi.order_id,
               oi.product_id,
               p.name AS product_name,
               oi.qty,
               oi.price_cents
        FROM order_item oi
        JOIN product p ON p.product_id = oi.product_id
        ORDER BY oi.order_item_id
        LIMIT %s;
        """,
        (limit,)
    )


def create_order_item(order_id: int, product_id: int, qty: int, price_cents: int) -> tuple:
    return execute_returning(
        """
        INSERT INTO order_item(order_id, product_id, qty, price_cents)
        VALUES (%s, %s, %s, %s)
        RETURNING order_item_id, order_id, product_id, qty, price_cents;
        """,
        (order_id, product_id, qty, price_cents)
    )


def update_order_item(order_item_id: int, qty: int, price_cents: int) -> tuple:
    return execute_returning(
        """
        UPDATE order_item
        SET qty = %s,
            price_cents = %s
        WHERE order_item_id = %s
        RETURNING order_item_id, order_id, product_id, qty, price_cents;
        """,
        (qty, price_cents, order_item_id)
    )


def delete_order_item(order_item_id: int) -> int:
    return execute_no_return(
        """
        DELETE FROM order_item
        WHERE order_item_id = %s;
        """,
        (order_item_id,)
    )

def query_orders_by_period_and_total(start_date, end_date, min_total_cents):
    """
    Повертає (rows, elapsed_ms)
    """
    sql = """
        SET search_path = simple_shop, public;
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
        WHERE o.created_at BETWEEN %s AND %s
        GROUP BY o.order_id, c.full_name, c.email, o.created_at
        HAVING SUM(oi.qty * oi.price_cents) >= %s
        ORDER BY total_cents DESC;
    """

    with tx() as cur:
        t0 = time.perf_counter()
        # окремо виконаємо SET, бо psycopg не дозволяє кілька команд в одному execute
        cur.execute("SET search_path = simple_shop, public;")
        cur.execute(sql.split("SET search_path = simple_shop, public;")[-1], (start_date, end_date, min_total_cents))
        rows = cur.fetchall()
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return rows, elapsed_ms


def query_customers_with_min_orders_and_email(email_mask, min_orders):
    sql = """
        SET search_path = simple_shop, public;
        SELECT
            c.customer_id,
            c.full_name,
            c.email,
            COUNT(o.order_id) AS orders_count,
            MIN(o.created_at) AS first_order_at,
            MAX(o.created_at) AS last_order_at
        FROM customer c
        LEFT JOIN "order" o ON o.customer_id = c.customer_id
        WHERE c.email ILIKE %s
        GROUP BY c.customer_id, c.full_name, c.email
        HAVING COUNT(o.order_id) >= %s
        ORDER BY orders_count DESC, last_order_at DESC;
    """

    with tx() as cur:
        t0 = time.perf_counter()
        cur.execute("SET search_path = simple_shop, public;")
        cur.execute(sql.split("SET search_path = simple_shop, public;")[-1], (email_mask, min_orders))
        rows = cur.fetchall()
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return rows, elapsed_ms


def query_daily_stats(start_date, end_date, min_order_total_cents):
    sql = """
        SET search_path = simple_shop, public;
        WITH order_totals AS (
            SELECT
                o.order_id,
                o.created_at,
                o.customer_id,
                SUM(oi.qty * oi.price_cents) AS total_cents
            FROM "order" o
            JOIN order_item oi ON oi.order_id = o.order_id
            WHERE o.created_at BETWEEN %s AND %s
            GROUP BY o.order_id, o.created_at, o.customer_id
            HAVING SUM(oi.qty * oi.price_cents) >= %s
        )
        SELECT
            date_trunc('day', ot.created_at)                      AS day,
            COUNT(DISTINCT ot.order_id)                           AS total_orders_per_day,
            SUM(ot.total_cents)                                   AS total_revenue_cents_per_day,
            (SUM(ot.total_cents)::numeric
            / NULLIF(COUNT(DISTINCT ot.order_id),0))              AS avg_check_cents,
            (SUM(ot.total_cents)/100.0)                           AS total_revenue_currency_per_day,
            ((SUM(ot.total_cents)::numeric
            / NULLIF(COUNT(DISTINCT ot.order_id),0))/100.0)       AS avg_check_currency
        FROM order_totals ot
        GROUP BY date_trunc('day', ot.created_at)
        ORDER BY day;
    """

    with tx() as cur:
        t0 = time.perf_counter()
        cur.execute("SET search_path = simple_shop, public;")
        cur.execute(sql.split("SET search_path = simple_shop, public;")[-1],
                    (start_date, end_date, min_order_total_cents))
        rows = cur.fetchall()
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return rows, elapsed_ms
