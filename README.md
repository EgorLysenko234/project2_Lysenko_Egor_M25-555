# Проект 2: Примитивная база данных
# Автор: Лысенко Егор, M25-555

## Описание
Консольное приложение для работы с простой базой данных на Python.

## Установка

```bash
# Клонирование репозитория
git clone https://github.com/EgorLysenko234/project2_Lysenko_Egor_M25-555.git
cd /mnt/shared/project2_Lysenko_Egor_M25-555

# Установка Poetry (если не установлен)
sudo apt install python3-poetry

# Настройка Poetry
poetry config virtualenvs.in-project true

# Установка зависимостей
make install

# Сборка пакета
make build

# Запуск
database или make database


### Доступные команды:

# Справка
help

# Выход
exit

### Управление таблицами:

# Создание таблицы
create_table <имя_таблицы> <столбец1:тип> <столбец2:тип> ...

# Просмотр таблиц
list_tables

# Удаление таблицы
drop_table <имя_таблицы>

### CRUD операции:

# Добавление записи (INSERT)
insert into <имя_таблицы> values (<значение1>, <значение2>, ...)

# Чтение записей (SELECT)
Все записи
select from <имя_таблицы>

С условием WHERE
select from <имя_таблицы> where <столбец> = <значение>

# Обновление записей (UPDATE)
update <имя_таблицы> set <столбец> = <новое_значение> where <условие>

# Удаление записей (DELETE)
delete from <имя_таблицы> where <условие>

### Запись на asciinema

# Запись №1: Управление таблицами 
https://asciinema.org/a/5BsvaMUyaxEWq0Kv

# Запись №2: CRUD операции
https://asciinema.org/a/6OaEFDPAhZk1EUNN 
