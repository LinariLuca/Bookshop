import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import BookShop as module
from BookShop import BookShop, check_master_password, clean_isbn

ORIGINAL = Path(module.DEFAULT_FILE)


class BookShopTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / "books.json"
        shutil.copy(ORIGINAL, self.path)
        self.shop = BookShop(self.path)

    def tearDown(self):
        self.folder.cleanup()

    def saved(self):
        return json.loads(self.path.read_text(encoding="utf-8"))["Books"]

    def test_the_shipped_data_is_valid(self):
        for book in BookShop(ORIGINAL).books:
            for field, value in book.items():
                self.assertEqual(module.validate_field(field, value), value, book["Title"])
        isbns = [b["ISBN"] for b in BookShop(ORIGINAL).books]
        self.assertEqual(len(isbns), len(set(isbns)))

    def test_add_validates_and_normalises_then_saves(self):
        before = self.shop.count()
        book = self.shop.add_book("Dune", "Frank Herbert", "978-0-441-17271-9", "ebook", "English", "1965", "Chilton")
        self.assertEqual((book["ISBN"], book["Format"]), ("9780441172719", "eBook"))
        self.assertEqual(len(self.saved()), before + 1)

    def test_invalid_book_is_refused_and_nothing_is_saved(self):
        before = self.saved()
        bad = [("", "a", "9780441172719", "Papier", "en", "1965", "p"),            # empty title
               ("x", "a", "9780441172719", "Papier", "en", "19x5", "p"),           # year not digits
               ("x", "a", "123", "Papier", "en", "1965", "p"),                      # ISBN too short
               ("x", "a", "9780441172710", "Papier", "en", "1965", "p"),            # wrong check digit
               ("x", "a", "9780441172719", "Hardcover", "en", "1965", "p"),         # unknown format
               ("x", "   ", "9780441172719", "Papier", "en", "1965", "p")]          # blank author
        for values in bad:
            with self.assertRaises(ValueError, msg=values):
                self.shop.add_book(*values)
        self.assertEqual(self.saved(), before)

    def test_duplicate_title_or_isbn_is_refused(self):
        with self.assertRaises(ValueError):
            self.shop.add_book("the hobbit", "x", "9780441172719", "Papier", "en", "1965", "p")
        with self.assertRaises(ValueError):
            self.shop.add_book("Other", "x", "9780261102217", "Papier", "en", "1965", "p")

    def test_modify_rejects_invalid_values_without_changing_the_file(self):
        before = self.saved()
        for field, value in [("Year", "sdsf332"), ("ISBN", "1234"), ("Format", "pdf"), ("Author", "  "), ("Title", "New"), ("Colour", "red")]:
            with self.assertRaises(ValueError, msg=field):
                self.shop.modify_book("The Hobbit", field, value)
        self.assertEqual(self.saved(), before)  # the old bug: invalid values used to be written anyway

    def test_modify_accepts_valid_values_and_any_letter_case(self):
        self.shop.modify_book("the hobbit", "year", "1938")
        self.assertEqual(next(b for b in self.saved() if b["Title"] == "The Hobbit")["Year"], "1938")

    def test_delete_removes_exactly_one_book(self):
        before = self.shop.count()
        self.shop.delete_book("1984")
        self.assertEqual(len(self.saved()), before - 1)
        with self.assertRaises(LookupError):
            self.shop.delete_book("1984")

    def test_accents_are_saved_as_real_characters(self):
        self.shop.add_book("Il Gattopardo", "Giuseppe Tomasi di Lampedusa", "9788807900327", "Papier", "Italiano", "1958", "Feltrinelli")
        self.assertIn("Lampedusa", self.path.read_text(encoding="utf-8"))
        self.shop.modify_book("Il Gattopardo", "Language", "Italiano è bello")
        self.assertIn("è", self.path.read_text(encoding="utf-8"))

    def test_master_password_comes_from_the_environment_only(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertFalse(check_master_password(""))
            self.assertFalse(check_master_password("MasterOfBooks"))
        with mock.patch.dict(os.environ, {"BOOKSHOP_MASTER_PASSWORD": "s3cret"}):
            self.assertTrue(check_master_password("s3cret"))
            self.assertFalse(check_master_password("S3cret"))

    def test_clean_isbn(self):
        self.assertEqual(clean_isbn("978-0-261-10221-7"), "9780261102217")


if __name__ == "__main__":
    unittest.main()
