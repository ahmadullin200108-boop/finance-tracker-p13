"""Тесты бизнес-логики: чистые функции без обращения к файлам."""
from datetime import date

import pytest

from app.logic import (
    build_summary,
    create_operation,
    format_summary,
    validate_amount,
    validate_category,
    validate_date,
)


class TestValidateAmount:
    def test_accepts_dot_decimal(self):
        assert validate_amount("100.50") == 100.5

    def test_accepts_comma_decimal(self):
        assert validate_amount("100,50") == 100.5

    def test_strips_thousands_spaces(self):
        assert validate_amount("1 000") == 1000.0

    @pytest.mark.parametrize("raw", ["abc", ""])
    def test_rejects_not_a_number(self, raw):
        with pytest.raises(ValueError):
            validate_amount(raw)

    def test_rejects_zero(self):
        with pytest.raises(ValueError):
            validate_amount("0")

    def test_rejects_negative(self):
        with pytest.raises(ValueError):
            validate_amount("-5")


class TestValidateDate:
    def test_returns_iso_format(self):
        assert validate_date("2026-12-05") == "2026-12-05"

    def test_empty_means_today(self):
        assert validate_date("") == date.today().isoformat()

    @pytest.mark.parametrize(
        "raw",
        ["05.12.2026", "2026-13-01", "2026-02-29"],
    )
    def test_rejects_invalid_date(self, raw):
        with pytest.raises(ValueError):
            validate_date(raw)


class TestValidateCategory:
    def test_strips_whitespace(self):
        assert validate_category("  продукты ") == "продукты"

    def test_rejects_empty(self):
        with pytest.raises(ValueError):
            validate_category("   ")


class TestCreateOperation:
    def test_creates_expense(self):
        operation = create_operation("expense", "100,50", "продукты", "2026-12-05", "хлеб")
        assert operation == {
            "kind": "expense",
            "amount": 100.5,
            "category": "продукты",
            "date": "2026-12-05",
            "description": "хлеб",
        }

    def test_creates_income_with_default_date(self):
        operation = create_operation("income", "1000", "стипендия", "")
        assert operation["kind"] == "income"
        assert operation["date"] == date.today().isoformat()
        assert operation["description"] == ""

    def test_strips_description(self):
        operation = create_operation("expense", "10", "кафе", "2026-12-01", "  кофе  ")
        assert operation["description"] == "кофе"

    @pytest.mark.parametrize("kind", ["buy", ""])
    def test_rejects_unknown_kind(self, kind):
        with pytest.raises(ValueError):
            create_operation(kind, "10", "кафе", "2026-12-01")


class TestBuildSummary:
    def test_empty_operations_give_zeros(self):
        summary = build_summary([], "2026-12")
        assert summary["count"] == 0
        assert summary["income"] == 0.0
        assert summary["expense"] == 0.0
        assert summary["balance"] == 0.0

    def test_income_minus_expense_is_balance(self):
        operations = [
            {"kind": "income", "amount": 1000.0, "category": "стипендия", "date": "2026-12-10"},
            {"kind": "expense", "amount": 100.5, "category": "продукты", "date": "2026-12-05"},
        ]
        summary = build_summary(operations, "2026-12")
        assert summary["count"] == 2
        assert summary["income"] == 1000.0
        assert summary["expense"] == 100.5
        assert summary["balance"] == 899.5

    def test_filters_only_requested_month(self):
        operations = [
            {"kind": "income", "amount": 500.0, "category": "подработка", "date": "2026-11-20"},
            {"kind": "income", "amount": 300.0, "category": "стипендия", "date": "2026-12-10"},
        ]
        summary = build_summary(operations, "2026-12")
        assert summary["count"] == 1
        assert summary["income"] == 300.0

    def test_aggregates_same_category(self):
        operations = [
            {"kind": "expense", "amount": 100.0, "category": "продукты", "date": "2026-12-01"},
            {"kind": "expense", "amount": 50.0, "category": "продукты", "date": "2026-12-02"},
        ]
        summary = build_summary(operations, "2026-12")
        assert summary["categories"]["продукты"]["expense"] == 150.0

    def test_separates_income_and_expense_categories(self):
        operations = [
            {"kind": "income", "amount": 1000.0, "category": "стипендия", "date": "2026-12-10"},
            {"kind": "expense", "amount": 100.5, "category": "продукты", "date": "2026-12-05"},
        ]
        summary = build_summary(operations, "2026-12")
        assert summary["categories"]["стипендия"]["income"] == 1000.0
        assert summary["categories"]["продукты"]["expense"] == 100.5

    def test_rounds_float_error(self):
        operations = [
            {"kind": "expense", "amount": 0.1, "category": "кафе", "date": "2026-12-01"},
            {"kind": "expense", "amount": 0.2, "category": "кафе", "date": "2026-12-02"},
        ]
        summary = build_summary(operations, "2026-12")
        assert summary["expense"] == 0.3

    def test_rejects_bad_month_format(self):
        with pytest.raises(ValueError):
            build_summary([], "12-2026")


class TestFormatSummary:
    def test_contains_income_line(self):
        summary = build_summary(
            [{"kind": "income", "amount": 1000.0, "category": "стипендия", "date": "2026-12-10"}],
            "2026-12",
        )
        text = format_summary(summary)
        assert "Доходы:   1000.00 руб." in text

    def test_contains_balance_line(self):
        summary = build_summary(
            [
                {"kind": "income", "amount": 1000.0, "category": "стипендия", "date": "2026-12-10"},
                {"kind": "expense", "amount": 100.5, "category": "продукты", "date": "2026-12-05"},
            ],
            "2026-12",
        )
        assert "Баланс:   899.50 руб." in format_summary(summary)
