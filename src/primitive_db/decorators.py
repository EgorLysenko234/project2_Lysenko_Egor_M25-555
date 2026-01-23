#!/usr/bin/env python3
"""Модуль декораторов для улучшения кода базы данных."""

import functools
import time
from typing import Any, Callable, Dict

_GLOBAL_CACHE: Dict[str, Any] = {}


def handle_db_errors(func: Callable) -> Callable:
    """
    Декоратор для обработки ошибок базы данных.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:

        func_name = func.__name__

        try:
            return func(*args, **kwargs)
        except Exception as e:

            if isinstance(e, FileNotFoundError):
                print("Ошибка: Файл данных не найден.")
            elif isinstance(e, KeyError):
                print("Ошибка: Таблица или столбец не найден.")
            elif isinstance(e, (ValueError, TypeError)):
                print(f"Ошибка: {e}")
            else:
                print(f"Произошла непредвиденная ошибка: {type(e).__name__}")

            if func_name in ["create_table", "drop_table"]:

                return args[0] if args else {}

            elif func_name == "select":
                return []

            elif func_name in ["insert", "update", "delete"]:
                return 0

            else:
                return None

    return wrapper


def confirm_action(action_name: str) -> Callable:
    """
    Декоратор для подтверждения опасных операций.
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            prompt_msg = (
                f'\n Вы уверены, что хотите '
                f'выполнить "{action_name}" [y/n]:'
)
            response = input(prompt_msg)

            if response.lower() != 'y':
                print(" Операция отменена.")

                return args[0] if args and len(args) > 0 else None

            print(" Подтверждение получено, выполняю операцию...")
            return func(*args, **kwargs)
        return wrapper
    return decorator


def log_time(func: Callable) -> Callable:
    """Декоратор для замера времени выполнения функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        start_time = time.monotonic()
        result = func(*args, **kwargs)
        elapsed_time = time.monotonic() - start_time

        print(f" Функция '{func.__name__}' выполнилась за {elapsed_time:.3f} секунд")
        return result
    return wrapper


def create_cacher() -> Callable:
    """
    Функция для кэширования.
    """
    def cache_result(key: str, value_func: Callable) -> Any:
        """
        Возвращает значение из кэша или вычисляет и сохраняет его.
        """
        if key in _GLOBAL_CACHE:
            print(f" Кэшированный результат для ключа: {key}")
            return _GLOBAL_CACHE[key]

        print(f" Новое значение для ключа: {key}")
        result = value_func()
        _GLOBAL_CACHE[key] = result
        return result

    return cache_result


def clear_cache() -> None:
    """Очищает глобальный кэш."""
    _GLOBAL_CACHE.clear()


query_cacher = create_cacher()

__all__ = ['handle_db_errors', 'confirm_action', 'log_time', 
           'create_cacher', 'query_cacher', 'clear_cache']
