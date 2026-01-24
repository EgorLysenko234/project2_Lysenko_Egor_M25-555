#!/usr/bin/env python3
"""Парсеры для команд базы данных."""

from typing import Any, Dict, List, Tuple

from .constants import (
    COLUMN_TYPE_SEPARATOR,
    SET_SEPARATOR,
    SUPPORTED_TYPES,
    VALUE_SEPARATOR,
    WHERE_SEPARATOR,
)


def validate_column_definitions(columns: List[str]) -> List[Tuple[str, str]]:
    """Проверяет и парсит определения столбцов."""
    if not columns:
        raise ValueError("Необходимо указать хотя бы один столбец")

    parsed_columns = []
    seen_names = set()

    for col_def in columns:
        col_def = col_def.strip()

        if COLUMN_TYPE_SEPARATOR not in col_def:
            msg = (
                f"Некорректное определение столбца: {col_def}. "
                f"Используйте формат 'имя{COLUMN_TYPE_SEPARATOR}тип'"
            )
            raise ValueError(msg)

        name, col_type = col_def.split(COLUMN_TYPE_SEPARATOR, 1)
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
            types_str = ', '.join(sorted(SUPPORTED_TYPES))
            msg = (
                f"Неподдерживаемый тип данных: {col_type}. "
                f"Допустимые типы: {types_str}"
            )
            raise ValueError(msg)

        parsed_columns.append((name, col_type))

    return parsed_columns


def validate_value_type(value: str, expected_type: str) -> Any:
    """Преобразует строковое значение к нужному типу с проверкой."""
    value = value.strip()

    if expected_type == "int":
        try:
            return int(value)
        except ValueError:
            raise ValueError(f"Невозможно преобразовать '{value}' в int")

    elif expected_type == "str":
        if (value.startswith('"') and value.endswith('"')) or \
           (value.startswith("'") and value.endswith("'")):
            return value[1:-1]
        return value

    elif expected_type == "bool":
        value_lower = value.lower()
        if value_lower in ("true", "yes", "1"):
            return True
        elif value_lower in ("false", "no", "0"):
            return False
        else:
            raise ValueError(f"Невозможно преобразовать '{value}' в bool")

    else:
        raise ValueError(f"Неподдерживаемый тип: {expected_type}")


def parse_values(
    values_str: str, column_types: List[Tuple[str, str]]
) -> Dict[str, Any]:
    """Парсит строку значений и возвращает словарь с проверкой типов."""
    values_str = values_str.strip()
    if values_str.startswith("(") and values_str.endswith(")"):
        values_str = values_str[1:-1]

    values = []
    current = ""
    in_quotes = False
    quote_char = None

    for char in values_str:
        if char in ('"', "'") and (not in_quotes or quote_char == char):
            in_quotes = not in_quotes
            quote_char = char if in_quotes else None
            current += char
        elif char == VALUE_SEPARATOR and not in_quotes:
            values.append(current.strip())
            current = ""
        else:
            current += char

    if current:
        values.append(current.strip())

    if len(values) != len(column_types) - 1:
        msg = f"Ожидается {len(column_types)-1} значений, получено {len(values)}"
        raise ValueError(msg)

    result = {"ID": None}

    for i, (col_name, col_type) in enumerate(column_types[1:], 0):
        try:
            result[col_name] = validate_value_type(values[i], col_type)
        except ValueError as e:
            raise ValueError(f"Ошибка в значении для '{col_name}': {e}")

    return result


def parse_condition(condition_str: str) -> Tuple[str, Any]:
    """Парсит условие WHERE в формате 'столбец = значение'."""

    if WHERE_SEPARATOR not in condition_str:
        msg = (
            f"Некорректное условие: {condition_str}. "
            f"Используйте формат 'столбец {WHERE_SEPARATOR} значение'"
        )
        raise ValueError(msg)

    parts = condition_str.split(WHERE_SEPARATOR, 1)
    column = parts[0].strip()
    value = parts[1].strip()

    return column, value


def parse_set_clause(set_str: str) -> Dict[str, Any]:
    """Парсит SET часть команды UPDATE."""
    result = {}

    parts = []
    current = ""
    in_quotes = False
    quote_char = None

    for char in set_str:
        if char in ('"', "'") and (not in_quotes or quote_char == char):
            in_quotes = not in_quotes
            quote_char = char if in_quotes else None
        elif char == VALUE_SEPARATOR and not in_quotes:
            parts.append(current.strip())
            current = ""
            continue

        current += char

    if current:
        parts.append(current.strip())

    for part in parts:
        if SET_SEPARATOR not in part:
            raise ValueError(f"Некорректное выражение SET: {part}")

        col_name, col_value = part.split(SET_SEPARATOR, 1)
        result[col_name.strip()] = col_value.strip()

    return result
