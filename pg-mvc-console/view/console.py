import config


def print_rows(rows, headers=None):
    """
    rows - це список tuple з БД.
    headers - список назв колонок (опційно).
    """
    if headers:
        print(" | ".join(headers))
        print("-" * 60)

    for r in rows:
        print(" | ".join(str(x) for x in r))

    print("-" * 60)
    print(f"{len(rows)} рядків (показано максимум {config.PAGE_LIMIT})")
    print()


def print_success(msg: str):
    print(f"[OK] {msg}\n")


def print_error(msg: str):
    print(f"[ПОМИЛКА] {msg}\n")


def main_menu():
    print("=== SIMPLE SHOP MENU ===")
    print("1. Переглянути дані")
    print("2. Додати запис")
    print("3. Оновити запис")
    print("4. Видалити запис")
    print("5. Вихід")
    print("6. Аналітичні запити")
    choice = input("Ваш вибір: ").strip()
    return choice


def choose_table():
    print("Оберіть таблицю:")
    print("1. customer")
    print("2. product")
    print("3. order")
    print("4. order_item")
    return input("Ваш вибір: ").strip()
