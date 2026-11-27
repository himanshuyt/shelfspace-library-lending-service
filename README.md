# ShelfSpace – Library Lending Service

A small Python project that manages books, their physical copies, and borrowing records.

## Features

- Store book details and individual book copies.
- Borrow an available copy using its ISBN.
- Set a due date 14 days after checkout.
- Return borrowed books and make copies available again.
- Handle missing books, unavailable copies, missing loans, and repeated returns.
- Keep storage code separate from library rules using repositories.

## Project files

- `models.py` – Book, copy, and loan data classes.
- `store.py` – In-memory repositories for books, copies, and loans.
- `library_service.py` – Borrowing and returning rules.
- `exceptions.py` – Custom errors.
- `tests/test_library_service.py` – Automated tests.

## Requirements

- Python 3.12 or newer
- pytest

Install pytest:

```bash
python -m pip install pytest
```

## Run the tests

Run this command from the project folder:

```bash
python -m pytest -v
```
