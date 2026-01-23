#!/usr/bin/env python3
"""Вспомогательные функции для работы с файлами и JSON."""

import json
import os
from typing import Dict, Any, List


def get_table_data_path(table_name: str) -> str:
    """Возвращает путь к файлу данных таблицы."""

    if not os.path.exists("data"):
        os.makedirs("data", exist_ok=True)

    return os.path.join("data", f"{table_name}.json")


def save_table_data(table_name: str, data: List[Dict[str, Any]]) -> None:
    """Сохраняет данные таблицы в JSON-файл."""
    filepath = get_table_data_path(table_name)

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_table_data(table_name: str) -> List[Dict[str, Any]]:
    """Загружает данные таблицы из JSON-файла.
    Args: table_name: Имя таблицы
    Returns: Список записей таблицы (каждая запись - словарь)
    """
    filepath = get_table_data_path(table_name)

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:

        return []
    except json.JSONDecodeError:
        print(f"Внимание: файл {filepath} поврежден. Создаем новую таблицу.")
        return []


def load_metadata(filepath: str = "db_meta.json") -> Dict[str, Any]:
    """Загружает метаданные базы данных из JSON-файла."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        print(f"Внимание: файл {filepath} поврежден. Создаем новую базу.")
        return {}


def save_metadata(data: Dict[str, Any], filepath: str = "db_meta.json") -> None:
    """Сохраняет метаданные базы данных в JSON-файл."""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
