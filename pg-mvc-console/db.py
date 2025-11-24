import psycopg
from contextlib import contextmanager
import config


def get_conn():
    """
    Створює нове підключення до БД.
    Кожен виклик повертає окремий конект (простий варіант без пулу).
    """
    return psycopg.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        dbname=config.DB_NAME,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
    )


@contextmanager
def tx():
    """
    Контекстний менеджер транзакції.
    Використання:
        with tx() as cur:
            cur.execute("SQL", params)
            rows = cur.fetchall()
    Якщо є помилка -> rollback. Інакше -> commit.
    """
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
