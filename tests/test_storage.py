"""Тесты хранилища: побочные эффекты проверяются во временных файлах."""
import json

import pytest

from app.storage import DataCorruptedError, append_operation, load_operations, save_operations

OPERATION = {
    "kind": "expense",
    "amount": 100.5,
    "category": "продукты",
    "date": "2026-12-05",
    "description": "хлеб",
}


def test_load_missing_file_returns_empty(tmp_path):
    assert load_operations(tmp_path / "operations.json") == []


def test_append_then_load_returns_operation(tmp_path):
    path = tmp_path / "operations.json"
    append_operation(OPERATION, path)
    assert load_operations(path) == [OPERATION]


def test_append_preserves_existing(tmp_path):
    path = tmp_path / "operations.json"
    first = dict(OPERATION, description="первая")
    second = dict(OPERATION, description="вторая")
    append_operation(first, path)
    append_operation(second, path)
    assert load_operations(path) == [first, second]


def test_corrupted_file_raises(tmp_path):
    path = tmp_path / "operations.json"
    path.write_text("{сломанный json", encoding="utf-8")
    with pytest.raises(DataCorruptedError):
        load_operations(path)


def test_save_creates_missing_directories(tmp_path):
    path = tmp_path / "data" / "nested" / "operations.json"
    save_operations([OPERATION], path)
    assert load_operations(path) == [OPERATION]
