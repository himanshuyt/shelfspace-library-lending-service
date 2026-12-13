# ShelfSpace - Library Lending API

A library management REST API built using Python and FastAPI.

## Features

- View all books
- Checkout and return books
- Retrieve loan details
- Search books using relevance-based ranking
- SQLite database storage
- LRU cache for repeated searches
- Safe checkout when requests happen at the same time

## Technologies

- Python
- FastAPI
- SQLite
- Pytest
- HTTPX

## Installation

```bash
git clone https://github.com/himanshuyt/shelfspace-library-lending-service.git
cd shelfspace-library-lending-service
python -m pip install -r requirements.txt
```

## Run the application

The default setting uses the in-memory repositories:

```bash
python -m uvicorn app:app --reload
```

To use SQLite on Windows PowerShell:

```powershell
$env:STORE_TYPE="sqlite"
python -m uvicorn app:app --reload
```

SQLite uses `shelfspace.db` by default. Set `DATABASE_PATH` to use another database file.

API documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Welcome message |
| GET | /books | List all books |
| POST | /checkout | Borrow a book |
| POST | /return/{loan_id} | Return a book |
| GET | /loans/{loan_id} | Get loan details |
| GET | /books/search?q=Python | Search books |

## Checkout example

POST /checkout

```json
{
  "isbn": "ISBN001",
  "borrower_name": "Rahul"
}
```

## Search ranking

- Exact title match: +10 points
- Partial title match: +5 points
- Author match: +3 points
- Results sorted by score
- Maximum 10 results

Search results are stored in a small LRU cache. Repeated queries reuse the cached result. The cache is cleared after a checkout or return.

## SQLite storage

The SQLite database has three tables:

- `books` stores book details.
- `copies` stores each physical copy and its availability.
- `loans` stores borrowing records.

The application creates the tables when it starts. The repositories use the same methods as the in-memory repositories, so the service can work with either storage option.

## Checkout safety

Checkout uses a SQLite `BEGIN IMMEDIATE` transaction. SQLite obtains a write reservation before checking and updating availability. A partial unique index also prevents more than one active loan for the same copy.

## Run tests

```bash
python -m pytest tests/ -v
```
