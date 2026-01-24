#!/usr/bin/env python3
"""Константы базы данных."""

# Поддерживаемые типы данных
SUPPORTED_TYPES = {"int", "str", "bool"}

# Имена файлов и директорий
META_FILE = "db_meta.json"
DATA_DIR = "data"

# Сообщения об ошибках
ERROR_FILE_NOT_FOUND = "Ошибка: Файл данных не найден."
ERROR_TABLE_NOT_FOUND = "Ошибка: Таблица не найдена."
ERROR_COLUMN_NOT_FOUND = "Ошибка: Столбец не найден."
ERROR_VALIDATION = "Ошибка валидации: {}"

# Сообщения для пользователя
OPERATION_CANCELLED = " Операция отменена."
OPERATION_CONFIRMED = " Подтверждение получено, выполняю операцию..."

# Форматы времени
DATE_FORMAT = "%Y-%m-%dT%H:%M:%S.%f"

# Разделители
COLUMN_TYPE_SEPARATOR = ":"
VALUE_SEPARATOR = ","
WHERE_SEPARATOR = "="
SET_SEPARATOR = "="
