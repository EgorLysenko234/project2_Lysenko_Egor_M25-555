
def welcome():
    """Функция приветствия."""
    print("Первая попытка запустить проект!")
    print("***")
    print("<command> exit - выйти из программы")
    print("<command> help - справочная информация")

    command = input("Введите команду: ")
    if command == "exit":
        print("Выход из программы...")
        return False
    elif command == "help":
        print("=== Справка ===")
        print("exit - выход из программы")
        print("help - эта справка")
        print("===============")
        return True
    else:
        print(f"Неизвестная команда: {command}")
        return True
