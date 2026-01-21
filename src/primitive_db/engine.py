#!/usr/bin/env python3
"""Командный интерфейс базы данных."""

import shlex
import sys
from typing import List

from .utils import load_metadata, save_metadata, get_db_path
from .core import create_table, drop_table, list_tables


def print_help() -> None:
    """Выводит справочную информацию."""
    print("\n***Процесс работы с таблицей***")
    print("Функции:")
    print("<command> create_table <имя_таблицы> <столбец1:тип> .. - создать таблицу")
    print("<command> list_tables - показать список всех таблиц")
    print("<command> drop_table <имя_таблицы> - удалить таблицу")
    print("\nОбщие команды:")
    print("<command> exit - выход из программы")
    print("<command> help - справочная информация\n")


def parse_command(user_input: str) -> List[str]:
    """Разбирает введенную строку на команду и аргументы.
    Args:
        user_input: Введенная пользователем строка
    Returns:
        Список токенов (команда + аргументы)
    """
    try:
        tokens = shlex.split(user_input.strip())
        return tokens
    except ValueError as e:
        print(f"Ошибка разбора команды: {e}")
        return []


def handle_command(tokens: List[str], metadata: dict) -> dict:
    """Обрабатывает команду и возвращает обновленные метаданные.
    Args:
        tokens: Разобранные токены команды
        metadata: Текущие метаданные базы данных
    Returns:
        Обновленные метаданные
    """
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
            print("Ошибка: Недостаточно аргументов. "
                  "Использование: create_table <имя_таблицы> <столбец1:тип> ...")
            return metadata

        table_name = tokens[1]
        columns = tokens[2:]

        try:
            metadata = create_table(metadata, table_name, columns)

            save_metadata(get_db_path(), metadata)
        except ValueError as e:
            print(f"Ошибка: {e}")

    elif command == "drop_table":
        if len(tokens) != 2:
            print("Ошибка: Неверное количество аргументов. "
                  "Использование: drop_table <имя_таблицы>")
            return metadata

        table_name = tokens[1]

        try:
            metadata = drop_table(metadata, table_name)

            save_metadata(get_db_path(), metadata)
        except ValueError as e:
            print(f"Ошибка: {e}")

    elif command == "list_tables":
        list_tables(metadata)

    else:
        print(f"Функции '{command}' нет. Попробуйте снова.")

    return metadata


def run() -> None:
    """Основной цикл программы."""
    print("\n***База данных***")
    print_help()

    db_file = get_db_path()

    metadata = load_metadata(db_file)

    while True:
        try:
            user_input = input(">>>Введите команду: ").strip()

            if not user_input:
                continue

            tokens = parse_command(user_input)

            metadata = handle_command(tokens, metadata)

        except KeyboardInterrupt:
            print("\n\nПрограмма прервана пользователем.")
            break
        except EOFError:
            print("\n\nЗавершение работы...")
            break
        except Exception as e:
            print(f"Неожиданная ошибка: {e}")
            continue
