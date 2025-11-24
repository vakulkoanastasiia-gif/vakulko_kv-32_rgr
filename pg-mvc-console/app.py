from controller import menu
from view import console as view


def main():
    while True:
        choice = view.main_menu()

        if choice == "1":
            menu.handle_list()

        elif choice == "2":
            menu.handle_add()

        elif choice == "3":
            menu.handle_update()

        elif choice == "4":
            menu.handle_delete()

        elif choice == "5":
            print("До побачення 👋")
            break

        elif choice == "6":
            menu.handle_search()

        else:
            view.print_error("Невідомий пункт меню")


if __name__ == "__main__":
    main()
