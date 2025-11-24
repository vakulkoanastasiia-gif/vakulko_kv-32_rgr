from datetime import datetime


def to_int(prompt: str) -> int:
    """Читає int із консолі. Повторно питає поки не валідно."""
    while True:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            print("Введіть ціле число, будь ласка.")


def to_positive_int(prompt: str) -> int:
    while True:
        value = to_int(prompt)
        if value > 0:
            return value
        print("Значення має бути > 0")


def to_text(prompt: str, allow_empty=False) -> str:
    while True:
        raw = input(prompt).strip()
        if raw == "" and not allow_empty:
            print("Значення не може бути порожнім.")
        else:
            return raw


def to_datetime(prompt: str) -> datetime:
    """
    Читаємо дату/час формату 'YYYY-MM-DD HH:MM', наприклад 2025-10-26 13:40.
    Використаємо це для created_at при створенні замовлення вручну.
    """
    while True:
        raw = input(prompt + " (формат YYYY-MM-DD HH:MM, або пусто = now()): ").strip()
        if raw == "":
            return datetime.now()
        try:
            return datetime.strptime(raw, "%Y-%m-%d %H:%M")
        except ValueError:
            print("Невірний формат дати/часу.")
