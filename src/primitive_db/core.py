#!/usr/bin/env python3
"""Ядро базы данных - управление таблицами и их структурой."""

import json
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional


SUPPORTED_TYPES = {"int", "str", "bool"}


def validate_column_definitions(columns: List[str]) -> List[Tuple[str, str]]:
    """Проверяет и парсит определения столбцов."""
    if not columns:
        raise ValueError("Необходимо указать хотя бы один столбец")

    parsed_columns = []
    seen_names = set()

    for col_def in columns:

        col_def = col_def.strip()

        if ":" not in col_def:
            raise ValueError(f"Некорректное определение столбца: {col_def}. "
                           f"Используйте формат 'имя:тип'")

        name, col_type = col_def.split(":", 1)
        name = name.strip()
        col_type = col_type.strip().lower()

        if not name:
            raise ValueError("Имя столбца не может быть пустым")

        if name in seen_names:
            raise ValueError(f"Повторяющееся имя столбца: {name}")
        seen_names.add(name)

        if name.upper() == "ID":
            raise ValueError("Имя 'ID' зарезервировано системой")

        if col_type not in SUPPORTED_TYPES:
            raise ValueError(f"Неподдерживаемый тип данных: {col_type}. "
                           f"Допустимые типы: {', '.join(sorted(SUPPORTED_TYPES))}")

        parsed_columns.append((name, col_type))

    return parsed_columns


def create_table(metadata: Dict[str, Any], table_name: str, 
                columns: List[str]) -> Dict[str, Any]:
    """Создает новую таблицу в базе данных."""
    if not table_name.strip():
        raise ValueError("Имя таблицы не может быть пустым")

    table_name = table_name.strip()

    if table_name in metadata:
        raise ValueError(f'Таблица "{table_name}" уже существует.')

    try:
        parsed_columns = validate_column_definitions(columns)
    except ValueError as e:
        raise ValueError(f"Ошибка в определении столбцов: {e}")

    table_columns = [("ID", "int")]
    table_columns.extend(parsed_columns)

    metadata[table_name] = {
        "columns": table_columns,
        "created_at": datetime.now().isoformat(),
        "row_count": 0,
        "next_id": 1
    }

    columns_str = ", ".join([f"{name}:{typ}" for name, typ in table_columns])
    print(f'Таблица "{table_name}" успешно создана со столбцами: {columns_str}')

    return metadata


def drop_table(metadata: Dict[str, Any], table_name: str) -> Dict[str, Any]:
    """Удаляет таблицу из базы данных."""
    if table_name not in metadata:
        raise ValueError(f'Таблица "{table_name}" не существует.')

    del metadata[table_name]
    print(f'Таблица "{table_name}" успешно удалена.')

    return metadata


def list_tables(metadata: Dict[str, Any]) -> None:
    """Выводит список всех таблиц в базе данных."""
    if not metadata:
        print("В базе данных нет таблиц.")
        return

    print("Список таблиц:")
    for i, table_name in enumerate(metadata.keys(), 1):
        table_info = metadata[table_name]
        col_count = len(table_info["columns"]) - 1
        print(f"  {i}. {table_name} ({col_count} столбцов)")
