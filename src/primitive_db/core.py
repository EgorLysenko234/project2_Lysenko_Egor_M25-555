#!/usr/bin/env python3
"""Ядро базы данных."""

from datetime import datetime
from typing import Any, Dict, List, Tuple

from prettytable import PrettyTable

from .decorators import (
    clear_cache,
    confirm_action,
    create_cacher,
    handle_db_errors,
    log_time,
    query_cacher,
)
from .parser import (
    parse_condition,
    parse_set_clause,
    parse_values,
    validate_column_definitions,
    validate_value_type,
)
from .utils import load_metadata, load_table_data, save_metadata, save_table_data

cacher = create_cacher()

SUPPORTED_TYPES = {"int", "str", "bool"}

@handle_db_errors
def create_table(metadata: Dict[str, Any], table_name: str,
                columns: List[str]) -> Dict[str, Any]:
    """Создает новую таблицу в базе данных."""
    if not table_name.strip():
        raise ValueError("Имя таблицы не может быть пустым")

    table_name = table_name.strip()

    if table_name in metadata:
        raise ValueError(f'Таблица "{table_name}" уже существует.')

    parsed_columns = validate_column_definitions(columns)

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


@confirm_action("удаление таблицы")
@handle_db_errors
def drop_table(metadata: Dict[str, Any], table_name: str) -> Dict[str, Any]:
    """Удаляет таблицу из базы данных."""
    if table_name not in metadata:
        raise ValueError(f'Таблица "{table_name}" не существует.')

    del metadata[table_name]

    clear_cache()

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


@log_time
@handle_db_errors
def insert(metadata: Dict[str, Any], table_name: str,
           values_str: str) -> Dict[str, Any]:
    """Добавляет новую запись в таблицу."""
    if table_name not in metadata:
        raise ValueError(f'Таблица "{table_name}" не существует.')

    table_info = metadata[table_name]
    columns = table_info["columns"]

    values_dict = parse_values(values_str, columns)

    new_id = table_info.get("next_id", 1)
    values_dict["ID"] = new_id

    table_data = load_table_data(table_name)

    table_data.append(values_dict)

    table_info["next_id"] = new_id + 1
    table_info["row_count"] = len(table_data)

    save_table_data(table_name, table_data)
    save_metadata(metadata)

    clear_cache()

    print(f'Запись с ID={new_id} успешно добавлена в таблицу "{table_name}".')
    return new_id


@log_time
@handle_db_errors
def select(table_name: str, where_clause: str = None) -> List[Dict[str, Any]]:
    """Выбирает записи из таблицы с возможным условием WHERE."""

    def _execute_select() -> List[Dict[str, Any]]:
        """Внутренняя функция для выполнения SELECT запроса."""
        table_data = load_table_data(table_name)

        if not where_clause:
            return table_data

        column, value = parse_condition(where_clause)

        metadata = load_metadata()
        if table_name not in metadata:
            raise ValueError(f'Таблица "{table_name}" не существует.')

        table_info = metadata[table_name]
        columns_dict = {name: typ for name, typ in table_info["columns"]}

        if column not in columns_dict:
            msg = f"Столбец '{column}' не существует в таблице '{table_name}'"
            raise ValueError(msg)

        value = validate_value_type(value, columns_dict[column])

        filtered = [
            record for record in table_data
            if column in record and record[column] == value
        ]

        return filtered

    cache_key = f"{table_name}_{where_clause}"

    return query_cacher(cache_key, _execute_select)


@log_time
@handle_db_errors
def update(metadata: Dict[str, Any], table_name: str,
           set_clause: str, where_clause: str) -> int:
    """Обновляет записи в таблице."""
    if table_name not in metadata:
        raise ValueError(f'Таблица "{table_name}" не существует.')

    table_info = metadata[table_name]
    columns_dict = {name: typ for name, typ in table_info["columns"]}

    set_dict = parse_set_clause(set_clause)
    where_column, where_value = parse_condition(where_clause)

    where_value = where_value.strip()
    if (where_value.startswith('"') and where_value.endswith('"')) or \
       (where_value.startswith("'") and where_value.endswith("'")):
        where_value = where_value[1:-1]

    table_data = load_table_data(table_name)

    updated_count = 0
    for record in table_data:
        if where_column in record and str(record[where_column]) == where_value:
            for col, new_value in set_dict.items():
                if col in columns_dict:
                    converted_value = validate_value_type(new_value, columns_dict[col])
                    record[col] = converted_value
                else:
                    raise ValueError(
                        f"Столбец '{col}' не существует в таблице '{table_name}'"
                    )
            updated_count += 1

    if updated_count > 0:
        save_table_data(table_name, table_data)
        table_info["row_count"] = len(table_data)
        save_metadata(metadata)

        clear_cache()

        print(
            f'Запись(и) в таблице "{table_name}" успешно обновлена(ы).'
            f' Обновлено записей: {updated_count}'
        )

    return updated_count


@confirm_action("удаление записей")
@log_time
@handle_db_errors
def delete(metadata: Dict[str, Any], table_name: str, where_clause: str) -> int:
    """Удаляет записи из таблицы по условию WHERE."""
    column, value = parse_condition(where_clause)

    if table_name not in metadata:
        raise ValueError(f'Таблица "{table_name}" не существует.')

    table_info = metadata[table_name]
    columns_dict = {name: typ for name, typ in table_info["columns"]}

    if column not in columns_dict:
        raise ValueError(f'Столбец "{column}" не существует.')

    value = validate_value_type(value, columns_dict[column])

    table_data = load_table_data(table_name)

    filtered_data = [
        record for record in table_data
        if not (column in record and record[column] == value)
    ]

    deleted_count = len(table_data) - len(filtered_data)

    if deleted_count > 0:
        save_table_data(table_name, filtered_data)
        metadata[table_name]["row_count"] = len(filtered_data)
        save_metadata(metadata)

        clear_cache()

        print(
            f'Запись(и) успешно удалена(ы) из таблицы "{table_name}". '
            f'Удалено записей: {deleted_count}'
        )

    return deleted_count


def show_table_info(metadata: Dict[str, Any], table_name: str) -> None:
    """Выводит информацию о таблице."""
    if table_name not in metadata:
        raise ValueError(f'Таблица "{table_name}" не существует.')

    table_info = metadata[table_name]
    columns = table_info["columns"]

    print(f"Таблица: {table_name}")
    print("Столбцы:", ", ".join([f"{name}:{typ}" for name, typ in columns]))
    print(f"Количество записей: {table_info.get('row_count', 0)}")


def display_table(data: List[Dict[str, Any]], columns: List[Tuple[str, str]]) -> None:
    """Выводит данные в виде красивой таблицы."""
    if not data:
        print("Нет данных для отображения.")
        return

    table = PrettyTable()

    headers = [name for name, _ in columns]
    table.field_names = headers

    for record in data:
        row = []
        for col_name, _ in columns:
            value = record.get(col_name, "")
            if isinstance(value, bool):
                row.append("True" if value else "False")
            else:
                row.append(value)
        table.add_row(row)

    table.align = "l"
    print(table)
