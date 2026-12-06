
# ShelfSpace - Library Lending API

A library management REST API built using Python and FastAPI.

## Features

- View all books
- Checkout books
- Return borrowed books
- Retrieve loan details
- Search books using relevance-based ranking
- HTTP error handling
- Automated API tests

## Technologies

- Python
- FastAPI
- Pydantic
- Pytest
- HTTPX

## Installation

```bash
git clone https://github.com/himanshuyt/shelfspace-library-lending-service.git
cd shelfspace-library-lending-service

python -m pip install -r requirements.txt
```

## Run the application

```bash
python -m uvicorn app:app --reload
```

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
- Results sorted by score in descending order
- Maximum 10 results

## Error handling

- 404: Book or loan not found
- 409: No available copy
- 400: Invalid return operation

## Run tests

```bash
python -m pytest tests/ -v
```

## Storage

The current implementation uses in-memory repositories and sample seed data. Data resets when the application restarts.
