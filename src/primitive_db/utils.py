#!/usr/bin/env python3
"""Вспомогательные функции для работы с файлами и JSON."""

import json
import os
from typing import Dict, Any


def load_metadata(filepath: str) -> Dict[str, Any]:
    """Загружает метаданные базы данных из JSON-файла.
    Args:
        filepath: Путь к файлу метаданных
    Returns:
        Словарь с метаданными или пустой словарь, если файл не существует
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        print(f"Внимание: файл {filepath} поврежден. Создаем новую базу.")
        return {}


def save_metadata(filepath: str, data: Dict[str, Any]) -> None:
    """Сохраняет метаданные базы данных в JSON-файл.
    Args:
        filepath: Путь к файлу метаданных
        data: Словарь с метаданными для сохранения
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_db_path() -> str:
    """Возвращает путь к файлу метаданных базы данных.
    Returns:
        Абсолютный путь к файлу db_meta.json
    """
    import os
    home_dir = os.path.expanduser("~")
    return os.path.join(home_dir, ".primitive_db", "db_meta.json")
