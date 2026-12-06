# ShelfSpace – Library Lending Service

ShelfSpace is a small library project built with Python. Week 2 adds a FastAPI web API and a book search feature.

## Features

- Store books and their physical copies.
- Borrow and return books.
- Set a due date 14 days after checkout.
- Search books by title or author.
- Show better search matches before partial matches.
- Return clear HTTP errors when a book copy or loan is not available.
- Test the service and API separately.

## Requirements

- Python 3.12 or newer

Install the required packages:

```bash
python -m pip install -r requirements.txt
```

## Run the API

```bash
uvicorn app:app --reload
```

Open the API documentation at `http://127.0.0.1:8000/docs`.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/books` | Get all books |
| GET | `/books/search?q=harry` | Search books by title or author |
| POST | `/checkout` | Borrow a book copy |
| POST | `/return/{loan_id}` | Return a borrowed book |
| GET | `/loans/{loan_id}` | Get a loan by its ID |

## Example requests

Get all books:

```bash
curl http://127.0.0.1:8000/books
```

Search for books:

```bash
curl "http://127.0.0.1:8000/books/search?q=harry"
```

Borrow a book:

```bash
curl -X POST http://127.0.0.1:8000/checkout -H "Content-Type: application/json" -d "{\"isbn\":\"1001\",\"borrower_name\":\"Rahul\"}"
```

Return a book:

```bash
curl -X POST http://127.0.0.1:8000/return/1
```

Get a loan:

```bash
curl http://127.0.0.1:8000/loans/1
```

## Run tests

Run all tests:

```bash
python -m pytest -v
```

Run only the Week 1 service tests:

```bash
python -m pytest tests/test_library_service.py -v
```

Run only the Week 2 API tests:

```bash
python -m pytest tests/test_api.py -v
```
