# 🛒 Python Bookshop Management

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://www.python.org/downloads/)

A **bookshop simulation** in Python (OOP). It manages a warehouse stored in a JSON file and lets you **list, add, modify and delete** books from a terminal menu.

---

## 🚀 Features

✅ Books saved in a JSON file (`Book_warehouse.json`), always written safely
✅ **Add** a book by typing its details, with checks: no empty fields, ISBN-13 with a valid check digit (hyphens allowed), year with digits only, format `Papier` or `eBook` (any letter case), no duplicate title or ISBN
✅ **Modify** one field of a book: the new value is checked **before** it is saved, so the file never contains wrong data
✅ **Delete** a book, protected by the shop owner's password
✅ Logic separated from the console (`BookShop.py`) and covered by tests

---

## 📂 Project Structure

- **main.py** – Console menu: `list | add | modify | delete | quit`
- **BookShop.py** – `BookShop` class: reading, validation and saving of the books
- **Book_warehouse.json** – The warehouse (sample data)
- **test_bookshop.py** – Automated tests

---

## 📦 Data Format (JSON)

```json
{
  "Books": [
    {
      "Title": "Moby Dick",
      "Author": "Herman Melville",
      "ISBN": "9780142437247",
      "Format": "Papier",
      "Language": "English",
      "Year": "1851",
      "Publishing_house": "Harper & Brothers"
    }
  ]
}
```

---

## ⚙️ Requirements

- Python 3.8+ (no external libraries)

---

## 💡 How to Run

1. Clone this repository: `git clone https://github.com/LinariLuca/Bookshop.git`
2. `cd Bookshop`
3. `python3 main.py` and choose an operation
4. To try **delete**, set the owner password before starting (it is not in the code, because the repository is public):
   - macOS / Linux: `export BOOKSHOP_MASTER_PASSWORD="choose-one"`
   - Windows (PowerShell): `$env:BOOKSHOP_MASTER_PASSWORD="choose-one"`

   Without it, deleting is simply disabled.

To run the tests: `python3 -m unittest -v`

---

## 📌 Future work / possible improvements

1. Quantity in stock for each book (several copies of the same title)
2. Borrowing with start and due date, as in a library
3. A graphical interface

---

## 📬 Contact & Collaboration

For questions, suggestions, or collaborations on this or **other larger projects**, feel free to reach out:

📧 **luca.linari@gmail.com**
