"""Бизнес-логика финансового трекера: чистые функции без побочных эффектов."""
from __future__ import annotations

import re
from datetime import date, datetime

DATE_FORMAT = "%Y-%m-%d"
MONTH_PATTERN = r"\d{4}-\d{2}"


class ValidationError(ValueError):
    """Нарушено правило валидации пользовательских данных."""


def validate_amount(raw) -> float:
    """Проверяет сумму: число, положительное, округлённое до копеек.

    Принимает запятую и пробелы-разделители: "100,50" -> 100.5.
    """
    if isinstance(raw, str):
        text = raw.strip().replace(" ", "").replace(",", ".")
    else:
        text = raw
    try:
        value = float(text)
    except (TypeError, ValueError):
        raise ValidationError("Сумма должна быть числом") from None
    if value <= 0:
        raise ValidationError("Сумма должна быть положительным числом")
    return round(value, 2)


def validate_date(raw: str) -> str:
    """Проверяет дату в формате YYYY-MM-DD; пустая строка означает сегодня."""
    if raw is None or not str(raw).strip():
        return date.today().isoformat()
    try:
        parsed = datetime.strptime(str(raw).strip(), DATE_FORMAT).date()
    except ValueError:
        raise ValidationError("Дата должна быть в формате YYYY-MM-DD") from None
    return parsed.isoformat()


def validate_category(raw: str) -> str:
    """Категория — непустая строка без лишних пробелов."""
    category = str(raw).strip()
    if not category:
        raise ValidationError("Категория не может быть пустой")
    return category


def create_operation(kind: str, amount_raw, category_raw, date_raw, description="") -> dict:
    """Создаёт операцию, валидируя все поля. Вход: доход или расход."""
    if kind not in ("income", "expense"):
        raise ValidationError("Тип операции должен быть income или expense")
    return {
        "kind": kind,
        "amount": validate_amount(amount_raw),
        "category": validate_category(category_raw),
        "date": validate_date(date_raw),
        "description": str(description).strip(),
    }


def build_summary(operations: list, month: str) -> dict:
    """Считает сводку за месяц YYYY-MM: итоги и разбивку по категориям."""
    prefix = str(month).strip()
    if not re.fullmatch(MONTH_PATTERN, prefix):
        raise ValidationError("Месяц должен быть в формате YYYY-MM")
    filtered = [op for op in operations if str(op.get("date", "")).startswith(prefix)]
    income_total = round(sum(op["amount"] for op in filtered if op["kind"] == "income"), 2)
    expense_total = round(sum(op["amount"] for op in filtered if op["kind"] == "expense"), 2)
    categories = {}
    for op in filtered:
        entry = categories.setdefault(op["category"], {"income": 0.0, "expense": 0.0})
        entry[op["kind"]] = round(entry[op["kind"]] + op["amount"], 2)
    return {
        "month": prefix,
        "count": len(filtered),
        "income": income_total,
        "expense": expense_total,
        "balance": round(income_total - expense_total, 2),
        "categories": dict(sorted(categories.items())),
    }


def format_summary(summary: dict) -> str:
    """Превращает словарь сводки в человекочитаемый текст."""
    lines = [
        f"Сводка: {summary['month']}",
        f"Операций: {summary['count']}",
        f"Доходы:   {summary['income']:.2f} руб.",
        f"Расходы:  {summary['expense']:.2f} руб.",
        f"Баланс:   {summary['balance']:.2f} руб.",
    ]
    if summary["categories"]:
        lines.append("По категориям:")
        for name, totals in summary["categories"].items():
            lines.append(
                f"  {name:<20} расходы {totals['expense']:>8.2f}  доходы {totals['income']:>8.2f}"
            )
    return "\n".join(lines)
