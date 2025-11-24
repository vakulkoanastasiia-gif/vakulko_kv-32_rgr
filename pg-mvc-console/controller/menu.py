from model import repositories as repo
from model import validators as val
from view import console as view
import config
from datetime import datetime



def handle_list():
    t = view.choose_table()
    if t == "1":
        rows = repo.list_customers(config.PAGE_LIMIT)
        view.print_rows(rows, headers=["customer_id", "full_name", "email"])
    elif t == "2":
        rows = repo.list_products(config.PAGE_LIMIT)
        view.print_rows(rows, headers=["product_id", "name", "price_cents"])
    elif t == "3":
        rows = repo.list_orders(config.PAGE_LIMIT)
        view.print_rows(rows, headers=["order_id", "customer_id", "full_name", "created_at"])
    elif t == "4":
        rows = repo.list_order_items(config.PAGE_LIMIT)
        view.print_rows(rows, headers=["order_item_id", "order_id", "product_id", "product_name", "qty", "price_cents"])
    else:
        view.print_error("Невідома таблиця.")


def handle_add():
    t = view.choose_table()
    try:
        if t == "1":  # customer
            full_name = val.to_text("ПІБ: ")
            email = val.to_text("Email: ")
            row = repo.create_customer(full_name, email)
            view.print_success(f"Створено клієнта: {row}")
        elif t == "2":  # product
            name = val.to_text("Назва товару: ")
            price_cents = val.to_positive_int("Ціна (в копійках/центах): ")
            row = repo.create_product(name, price_cents)
            view.print_success(f"Створено товар: {row}")
        elif t == "3":  # order
            customer_id = val.to_int("ID клієнта: ")
            created_at = val.to_datetime("Дата/час замовлення")  # або Enter для now()
            row = repo.create_order(customer_id, created_at)
            view.print_success(f"Створено замовлення: {row}")
        elif t == "4":  # order_item
            order_id = val.to_int("ID замовлення: ")
            product_id = val.to_int("ID товару: ")
            qty = val.to_positive_int("Кількість: ")
            price_cents = val.to_positive_int("Ціна (копійки/центи): ")
            row = repo.create_order_item(order_id, product_id, qty, price_cents)
            view.print_success(f"Створено позицію замовлення: {row}")
        else:
            view.print_error("Невідома таблиця.")
    except ValueError as e:
        view.print_error(str(e))


def handle_update():
    t = view.choose_table()
    try:
        if t == "1":  # customer
            cid = val.to_int("ID клієнта: ")
            full_name = val.to_text("Нове ПІБ: ")
            email = val.to_text("Новий Email: ")
            row = repo.update_customer(cid, full_name, email)
            if row:
                view.print_success(f"Оновлено клієнта: {row}")
            else:
                view.print_error("Клієнта не знайдено.")
        elif t == "2":  # product
            pid = val.to_int("ID товару: ")
            name = val.to_text("Нова назва: ")
            price_cents = val.to_positive_int("Нова ціна (копійки/центи): ")
            row = repo.update_product(pid, name, price_cents)
            if row:
                view.print_success(f"Оновлено товар: {row}")
            else:
                view.print_error("Товар не знайдено.")
        elif t == "4":  # order_item
            oi_id = val.to_int("ID рядка (order_item_id): ")
            qty = val.to_positive_int("Нова кількість: ")
            price_cents = val.to_positive_int("Нова ціна (копійки/центи): ")
            row = repo.update_order_item(oi_id, qty, price_cents)
            if row:
                view.print_success(f"Оновлено позицію замовлення: {row}")
            else:
                view.print_error("Позицію не знайдено.")
        else:
            view.print_error("Оновлення цієї таблиці поки не підтримано.")
    except ValueError as e:
        view.print_error(str(e))


def handle_delete():
    t = view.choose_table()
    try:
        if t == "1":  # customer
            cid = val.to_int("ID клієнта для видалення: ")
            count = repo.delete_customer(cid)
            if count > 0:
                view.print_success("Клієнта видалено.")
            else:
                view.print_error("Клієнта не знайдено.")
        elif t == "2":  # product
            pid = val.to_int("ID товару для видалення: ")
            count = repo.delete_product(pid)
            if count > 0:
                view.print_success("Товар видалено.")
            else:
                view.print_error("Товар не знайдено.")
        elif t == "3":  # order
            oid = val.to_int("ID замовлення для видалення: ")
            count = repo.delete_order(oid)
            if count > 0:
                view.print_success("Замовлення видалено.")
            else:
                view.print_error("Замовлення не знайдено.")
        elif t == "4":  # order_item
            oi_id = val.to_int("ID позиції для видалення: ")
            count = repo.delete_order_item(oi_id)
            if count > 0:
                view.print_success("Позицію замовлення видалено.")
            else:
                view.print_error("Позицію не знайдено.")
        else:
            view.print_error("Невідома таблиця.")
    except ValueError as e:
        view.print_error(str(e))


def handle_search():
    print("Аналітичні запити:")
    print("1. Замовлення за період + мінімальна сума")
    print("2. Клієнти з мінімальною кількістю замовлень + email LIKE")
    print("3. Денна статистика продажів")
    choice = input("Ваш вибір: ").strip()

    if choice == "1":
        start_raw = input("Початкова дата (YYYY-MM-DD): ").strip()
        end_raw   = input("Кінцева дата   (YYYY-MM-DD): ").strip()
        min_total = val.to_positive_int("Мінімальна сума замовлення (у копійках): ")

        start_dt = datetime.strptime(start_raw + " 00:00", "%Y-%m-%d %H:%M")
        end_dt   = datetime.strptime(end_raw   + " 23:59", "%Y-%m-%d %H:%M")

        rows, ms = repo.query_orders_by_period_and_total(start_dt, end_dt, min_total)
        view.print_rows(rows, headers=["order_id","full_name","email","created_at","total_cents","total_currency"])
        print(f"Час виконання: {ms:.2f} мс\n")

    elif choice == "2":
        email_mask = input("Шаблон email (напр. %@gmail.com): ").strip()
        min_orders = val.to_positive_int("Мінімум замовлень: ")

        rows, ms = repo.query_customers_with_min_orders_and_email(email_mask, min_orders)
        view.print_rows(rows, headers=["customer_id","full_name","email","orders_count","first_order_at","last_order_at"])
        print(f"Час виконання: {ms:.2f} мс\n")

    elif choice == "3":
        start_raw = input("Початкова дата (YYYY-MM-DD): ").strip()
        end_raw   = input("Кінцева дата   (YYYY-MM-DD): ").strip()
        min_total = val.to_positive_int("Мінімальна сума замовлення (копійки): ")

        start_dt = datetime.strptime(start_raw + " 00:00", "%Y-%m-%d %H:%M")
        end_dt   = datetime.strptime(end_raw   + " 23:59", "%Y-%m-%d %H:%M")

        rows, ms = repo.query_daily_stats(start_dt, end_dt, min_total)
        view.print_rows(rows, headers=[
            "day",
            "total_orders_per_day",
            "total_revenue_cents_per_day",
            "avg_check_cents",
            "total_revenue_currency_per_day",
            "avg_check_currency"
        ])
        print(f"Час виконання: {ms:.2f} мс\n")

    else:
        view.print_error("Невідомий запит.")