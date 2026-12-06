"""Интерфейс командной строки финансового трекера."""
from __future__ import annotations

import sys

from app.logic import build_summary, create_operation, format_summary
from app.storage import DataCorruptedError, append_operation, load_operations

USAGE = """Использование:
  python main.py add <сумма> <категория> [дата YYYY-MM-DD] [описание...]
  python main.py income <сумма> <категория> [дата YYYY-MM-DD] [описание...]
  python main.py list [YYYY-MM]
  python main.py summary <YYYY-MM>

Пример:
  python main.py add 100,50 продукты 2026-12-05 хлеб
  python main.py income 1000 стипендия 2026-12-10
  python main.py summary 2026-12

Коды возврата: 0 — успех, 1 — ошибка данных, 2 — ошибка вызова.
"""


def main(argv=None) -> int:
    argv = list(sys.argv if argv is None else argv)
    if len(argv) < 2:
        print(USAGE, end="")
        return 2
    command = argv[1]

    if command in ("add", "income"):
        kind = "expense" if command == "add" else "income"
        if len(argv) < 4:
            print(USAGE, end="")
            return 2
        amount_raw, category_raw = argv[2], argv[3]
        date_raw = argv[4] if len(argv) > 4 else ""
        description = " ".join(argv[5:]) if len(argv) > 5 else ""
        try:
            operation = create_operation(
                kind, amount_raw, category_raw, date_raw, description
            )
        except ValueError as exc:
            print(f"Ошибка: {exc}")
            return 1
        try:
            append_operation(operation)
        except DataCorruptedError as exc:
            print(f"Ошибка: {exc}")
            return 1
        label = "Доход" if kind == "income" else "Расход"
        print(
            f'{label} {operation["amount"]} руб. '
            f'на "{operation["category"]}" ({operation["date"]}).'
        )
        return 0

    if command == "list":
        month = argv[2] if len(argv) > 2 else ""
        try:
            operations = load_operations()
        except DataCorruptedError as exc:
            print(f"Ошибка: {exc}")
            return 1
        if month:
            operations = [
                op for op in operations
                if str(op.get("date", "")).startswith(month)
            ]
        if not operations:
            message = "Операций пока нет."
            if month:
                message = f"Операций за {month} нет."
            print(message)
            return 0
        for op in operations:
            sign = "+" if op["kind"] == "income" else "-"
            print(
                f'{op["date"]}  {sign}{op["amount"]:>10.2f} руб.  '
                f'{op["category"]}  {op["description"]}'
            )
        return 0

    if command == "summary":
        if len(argv) < 3:
            print(USAGE, end="")
            return 2
        try:
            summary = build_summary(load_operations(), argv[2])
        except ValueError as exc:
            print(f"Ошибка: {exc}")
            return 1
        except DataCorruptedError as exc:
            print(f"Ошибка: {exc}")
            return 1
        print(format_summary(summary))
        return 0

    print(USAGE, end="")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
