"""Хранилище операций: JSON-файл с защитой от повреждённых данных."""
from __future__ import annotations

import json
from pathlib import Path

DATA_FILE = Path("data/operations.json")


class DataCorruptedError(Exception):
    """Данные хранилища повреждены и не могут быть прочитаны."""


def load_operations(path: Path = DATA_FILE) -> list:
    """Читает операции из JSON-файла. Отсутствующий файл — пустой список."""
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise DataCorruptedError(
            f"Файл данных повреждён и не может быть прочитан: {path}"
        ) from exc
    if not isinstance(data, list):
        raise DataCorruptedError(
            f"Файл данных должен содержать список операций: {path}"
        )
    return data


def save_operations(operations: list, path: Path = DATA_FILE) -> None:
    """Сохраняет операции в JSON-файл, создавая каталог при необходимости."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(operations, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def append_operation(operation: dict, path: Path = DATA_FILE) -> None:
    """Добавляет одну операцию, сохраняя уже существующие."""
    operations = load_operations(path)
    operations.append(operation)
    save_operations(operations, path)
