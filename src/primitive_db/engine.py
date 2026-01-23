#!/usr/bin/env python3
"""Командный интерфейс базы данных с поддержкой CRUD."""

import shlex
import sys
from typing import List

from .core import (
    create_table,
    delete,
    display_table,
    drop_table,
    insert,
    list_tables,
    select,
    show_table_info,
    update,
)
from .utils import load_metadata, save_metadata


def print_help() -> None:
    """Выводит справочную информацию."""
    print("\n***Операции с данными***")
    print("Функции:")
    print(
        "<command> insert into <имя_таблицы> values "
        "(<значение1>, <значение2>, ...) - создать запись."
    )
    print(
        "<command> select from <имя_таблицы> where <столбец> = <значение> - "
        "прочитать записи по условию."
    )
    print("<command> select from <имя_таблицы> - прочитать все записи.")
    print(
        "<command> update <имя_таблицы> set <столбец1> = <новое_значение1> "
        "where <столбец_условия> = <значение_условия> - обновить запись."
    )
    print(
        "<command> delete from <имя_таблицы> where <столбец> = <значение> - "
        "удалить запись."
    )
    print("<command> info <имя_таблицы> - вывести информацию о таблице.")
    print("<command> list_tables - показать список всех таблиц.")
    print("<command> create_table <имя_таблицы> <столбец1:тип> ... - создать таблицу.")
    print("<command> drop_table <имя_таблицы> - удалить таблицу.")
    print("\nОбщие команды:")
    print("<command> exit - выход из программы")
    print("<command> help - справочная информация\n")


def parse_command(user_input: str) -> List[str]:
    """Разбирает введенную строку на команду и аргументы."""
    try:
        tokens = shlex.split(user_input.strip())
        return tokens
    except ValueError as e:
        print(f"Ошибка разбора команды: {e}")
        return []


def handle_insert(tokens: List[str], metadata: dict) -> dict:
    """Обрабатывает команду INSERT INTO."""
    if len(tokens) < 5 or tokens[0].lower() != "insert" or tokens[1].lower() != "into":
        print("Ошибка: Неверный формат команды INSERT.")
        print(
            "Использование: insert into <имя_таблицы> values "
            "(<значение1>, <значение2>, ...)"
        )
        return metadata

    table_name = tokens[2]

    values_str = " ".join(tokens[4:])

    try:
        insert(metadata, table_name, values_str)
    except ValueError as e:
        print(f"Ошибка: {e}")

    return metadata


def handle_select(tokens: List[str], metadata: dict) -> None:
    """Обрабатывает команду SELECT FROM."""
    if len(tokens) < 3 or tokens[0].lower() != "select" or tokens[1].lower() != "from":
        print("Ошибка: Неверный формат команды SELECT.")
        print(
            "Использование: select from <имя_таблицы> [where <условие>]"
        )
        return

    table_name = tokens[2]

    if table_name not in metadata:
        print(f'Ошибка: Таблица "{table_name}" не существует.')
        return

    if len(tokens) > 4 and tokens[3].lower() == "where":
        where_clause = " ".join(tokens[4:])
        data = select(table_name, where_clause)
    else:
        data = select(table_name)

    if data is None:
        print("Ошибка: Не удалось получить данные.")
        return

    table_info = metadata[table_name]
    columns = table_info["columns"]

    display_table(data, columns)


def handle_update(tokens: List[str], metadata: dict) -> dict:
    """Обрабатывает команду UPDATE."""
    if len(tokens) < 8:
        print("Ошибка: Неверный формат команды UPDATE.")
        print(
            "Использование: update <имя_таблицы> set <столбец>=<значение> "
            "where <условие>"
        )
        return metadata

    if tokens[0].lower() != "update":
        print("Ошибка: Команда должна начинаться с UPDATE")
        return metadata

    table_name = tokens[1]

    try:
        set_index = tokens.index("set")
        where_index = tokens.index("where")
    except ValueError:
        print("Ошибка: Отсутствует SET или WHERE в команде UPDATE")
        return metadata

    set_clause = " ".join(tokens[set_index+1:where_index])
    where_clause = " ".join(tokens[where_index+1:])

    try:
        update(metadata, table_name, set_clause, where_clause)
    except ValueError as e:
        print(f"Ошибка: {e}")

    return metadata


def handle_delete(tokens: List[str], metadata: dict) -> dict:
    """Обрабатывает команду DELETE FROM."""
    if len(tokens) < 5 or tokens[0].lower() != "delete" or tokens[1].lower() != "from":
        print("Ошибка: Неверный формат команды DELETE.")
        print("Использование: delete from <имя_таблицы> where <условие>")
        return metadata

    table_name = tokens[2]

    if tokens[3].lower() != "where":
        print("Ошибка: Отсутствует WHERE в команде DELETE")
        return metadata

    where_clause = " ".join(tokens[4:])

    try:
        delete(metadata, table_name, where_clause)
    except ValueError as e:
        print(f"Ошибка: {e}")

    return metadata


def handle_command(tokens: List[str], metadata: dict) -> dict:
    """Обрабатывает команду и возвращает обновленные метаданные."""
    if not tokens:
        return metadata

    command = tokens[0].lower()

    if command == "exit":
        print("Выход из программы...")
        sys.exit(0)

    elif command == "help":
        print_help()

    elif command == "create_table":
        if len(tokens) < 3:
            print("Ошибка: Недостаточно аргументов.")
            return metadata

        table_name = tokens[1]
        columns = tokens[2:]

        if not isinstance(metadata, dict):
            print("Внимание: Метаданные повреждены. Создаем новую базу.")
            metadata = {}

        result = create_table(metadata, table_name, columns)

        if isinstance(result, dict):
            metadata = result
            save_metadata(metadata)
        else:
            print("Предупреждение: create_table вернул неожиданный тип данных")

    elif command == "drop_table":
        if len(tokens) != 2:
            print("Ошибка: Неверное количество аргументов.")
            return metadata

        table_name = tokens[1]

        if not isinstance(metadata, dict):
            print("Внимание: Метаданные повреждены.")
            return metadata

        try:
            result = drop_table(metadata, table_name)
            if isinstance(result, dict):
                metadata = result
                save_metadata(metadata)
        except ValueError as e:
            print(f"Ошибка: {e}")

    elif command == "list_tables":

        if not isinstance(metadata, dict):
            print("Внимание: Метаданные повреждены.")
            metadata = {}

        list_tables(metadata)

    elif command == "insert":
        metadata = handle_insert(tokens, metadata)

    elif command == "select":
        handle_select(tokens, metadata)

    elif command == "update":
        metadata = handle_update(tokens, metadata)

    elif command == "delete":
        metadata = handle_delete(tokens, metadata)

    elif command == "info":
        if len(tokens) != 2:
            print("Ошибка: Использование: info <имя_таблицы>")
            return metadata

        table_name = tokens[1]
        try:
            show_table_info(metadata, table_name)
        except ValueError as e:
            print(f"Ошибка: {e}")

    else:
        print(
            f"Функции '{command}' нет. Попробуйте снова. "
            f"Используйте 'help' для справки."
        )

    return metadata


def run() -> None:
    """Основной цикл программы."""
    print("\n***Операции с данными***")
    print("Введите 'help' для справки, 'exit' для выхода")

    metadata = load_metadata()

    if not isinstance(metadata, dict):
        print("Внимание: Метаданные повреждены. Создаем новую базу.")
        metadata = {}

    while True:
        try:
            user_input = input(">>> Введите команду: ").strip()

            if not user_input:
                continue

            tokens = parse_command(user_input)

            metadata = handle_command(tokens, metadata)

        except KeyboardInterrupt:
            print("\nПрограмма прервана пользователем.")
            break
        except EOFError:
            print("\nЗавершение работы...")
            break
        except Exception as e:
            print(f"Неожиданная ошибка: {e}")
            continue
