"""
Bookshop logic (no input() and no print()): a warehouse of books stored in a JSON file.

File format: {"Books": [{"Title", "Author", "ISBN", "Format", "Language", "Year", "Publishing_house"}, ...]}
Every change is validated FIRST and only then written to disk, so the file never contains invalid data.
"""

import hmac
import json
import os
from pathlib import Path

# The file is looked up next to this script, so the program works from any folder.
DEFAULT_FILE = Path(__file__).with_name("Book_warehouse.json")
FIELDS = ("Title", "Author", "ISBN", "Format", "Language", "Year", "Publishing_house")
FORMATS = ("Papier", "eBook")
MASTER_PASSWORD_VARIABLE = "BOOKSHOP_MASTER_PASSWORD"


def check_master_password(candidate):
    """True if `candidate` equals the shop owner's password, read from an environment variable.

    The password is NOT stored in the code: it is a public repository. If the variable is not set,
    nobody can delete books. compare_digest avoids leaking the password through timing differences.
    """
    expected = os.environ.get(MASTER_PASSWORD_VARIABLE)
    return bool(expected) and hmac.compare_digest(candidate.encode(), expected.encode())


def clean_isbn(isbn):
    """Remove hyphens and spaces, check it is a valid ISBN-13 (13 digits + check digit) and return it."""
    digits = isbn.replace("-", "").replace(" ", "")
    if len(digits) != 13 or not digits.isdigit():
        raise ValueError("The ISBN must have exactly 13 digits")
    total = sum(int(d) * (3 if i % 2 else 1) for i, d in enumerate(digits[:12]))
    if (10 - total % 10) % 10 != int(digits[12]):
        raise ValueError("The ISBN check digit is wrong: please check the number")
    return digits


def validate_field(field, value):
    """Return the cleaned value of one field, or raise ValueError saying what is wrong."""
    value = str(value).strip()
    if not value:
        raise ValueError(f"{field} cannot be empty")
    if field == "ISBN":
        return clean_isbn(value)
    if field == "Year":
        if not value.isdigit():
            raise ValueError("The year must contain only digits")
        return value
    if field == "Format":
        for allowed in FORMATS:
            if value.lower() == allowed.lower():
                return allowed  # always stored with the official capital letters
        raise ValueError("The format can only be Papier or eBook")
    return value


class BookShop:
    def __init__(self, path=DEFAULT_FILE):
        self.path = Path(path)
        with open(self.path, encoding="utf-8") as f:
            self.books = json.load(f)["Books"]

    def titles(self):
        return [book["Title"] for book in self.books]

    def count(self):
        return len(self.books)

    def _find(self, title):
        """Return the book with this title (case-insensitive) or raise LookupError."""
        wanted = title.strip().lower()
        for book in self.books:
            if book["Title"].lower() == wanted:
                return book
        raise LookupError(f"No book titled '{title.strip()}'")

    def add_book(self, title, author, isbn, format, language, year, publishing_house):
        values = dict(zip(FIELDS, (title, author, isbn, format, language, year, publishing_house)))
        book = {field: validate_field(field, value) for field, value in values.items()}
        if book["Title"].lower() in (existing.lower() for existing in self.titles()):
            raise ValueError(f"The book '{book['Title']}' already exists")
        if book["ISBN"] in (existing["ISBN"] for existing in self.books):
            raise ValueError("A book with this ISBN already exists")
        self.books.append(book)
        self._save()
        return book

    def modify_book(self, title, field, value):
        """Change one field of a book. The new value is validated BEFORE anything is changed."""
        book = self._find(title)
        field = next((f for f in FIELDS if f.lower() == field.strip().lower()), None)
        if field is None:
            raise ValueError(f"The field must be one of: {', '.join(FIELDS)}")
        if field == "Title":
            raise ValueError("You cannot modify the book title")
        clean = validate_field(field, value)
        if field == "ISBN" and any(other["ISBN"] == clean for other in self.books if other is not book):
            raise ValueError("A book with this ISBN already exists")
        book[field] = clean
        self._save()
        return book

    def delete_book(self, title):
        """Remove the book with this title and return it. Asking for the password is the caller's job."""
        book = self._find(title)
        self.books.remove(book)
        self._save()
        return book

    def _save(self):
        # Write a copy first and then swap it in: a crash can never leave a half-written file.
        temporary = self.path.with_name(self.path.name + ".tmp")
        with open(temporary, "w", encoding="utf-8") as f:
            json.dump({"Books": self.books}, f, indent=4, ensure_ascii=False)
        os.replace(temporary, self.path)
