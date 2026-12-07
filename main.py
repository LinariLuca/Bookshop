"""Console bookshop: list, add, modify and delete books (deleting needs the shop owner's password)."""

import getpass

from BookShop import FIELDS, BookShop, check_master_password, MASTER_PASSWORD_VARIABLE


def show_books(shop):
    print(f"We currently have {shop.count()} books in stock:")
    for title in shop.titles():
        print(" -", title)


def add(shop):
    print("Enter the details of the new book (Enter on the title to cancel)")
    title = input("Title: ").strip()
    if not title:
        return
    values = [input(f"{field}: ") for field in FIELDS[1:]]
    shop.add_book(title, *values)
    print("I added a new book! 📘")


def modify(shop):
    title = input("Title of the book you want to change: ")
    print(f"Fields you can edit: {', '.join(FIELDS[1:])}")
    field = input("Which field? ")
    value = input("New value: ")
    book = shop.modify_book(title, field, value)
    print("Done:", book)


def delete(shop):
    if not check_master_password(getpass.getpass("Owner password: ")):
        print(f"Wrong password (or {MASTER_PASSWORD_VARIABLE} is not set): I cannot delete anything!")
        return
    show_books(shop)
    removed = shop.delete_book(input("Title of the book to delete permanently: "))
    print(f"Book '{removed['Title']}' deleted")


def main():
    shop = BookShop()
    print("Welcome to my bookshop, I hope it satisfies your desire to read! 🙂")
    show_books(shop)
    actions = {"list": show_books, "add": add, "modify": modify, "delete": delete}
    while True:
        try:
            choice = input("-" * 45 + "\nWhat do you want to do (list, add, modify, delete, quit)? ").strip().lower()
            if choice in ("", "quit"):
                print("Goodbye, I hope to see you again soon!")
                return
            if choice not in actions:
                print("Please choose one of: list, add, modify, delete, quit")
                continue
            actions[choice](shop)
        except (ValueError, LookupError) as problem:  # invalid input: say why and go back to the menu
            print("⚠️", problem)
        except (EOFError, KeyboardInterrupt):
            print()
            return


if __name__ == "__main__":
    main()
