#!/usr/bin/env python3

from .engine import run


def main() -> None:
    """Главная функция программы."""
    try:
        run()
    except KeyboardInterrupt:
        print("\nПрограмма завершена.")
    except Exception as e:
        print(f"Критическая ошибка: {e}")


if __name__ == "__main__":
    main()
