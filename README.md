# ShelfSpace - Library Lending API

A library management REST API built with Python and FastAPI.

## Features

- List books and search by title or author
- Checkout and return books
- Retrieve loan details
- SQLite database storage
- Safe checkout when requests happen at the same time
- ISBN-based book import with duplicate detection
- Database health endpoint
- Automated tests with pytest and GitHub Actions

## Requirements

- Python 3.10 or newer
- pip

## Fresh installation

```bash
git clone https://github.com/himanshuyt/shelfspace-library-lending-service.git
cd shelfspace-library-lending-service
python -m venv .venv
```

Activate the virtual environment:

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the API

The default configuration uses in-memory storage:

```bash
python -m uvicorn app:app --reload
```

To use SQLite on Windows PowerShell:

```powershell
$env:STORE_TYPE="sqlite"
python -m uvicorn app:app --reload
```

To use SQLite on macOS/Linux:

```bash
STORE_TYPE=sqlite python -m uvicorn app:app --reload
```

SQLite stores data in `shelfspace.db` by default. Set `DATABASE_PATH` to use a different file.

Open the API documentation at http://127.0.0.1:8000/docs.

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Welcome message |
| GET | /health | Check SQLite database connectivity |
| GET | /books | List all books |
| POST | /checkout | Borrow a book |
| POST | /return/{loan_id} | Return a book |
| GET | /loans/{loan_id} | Get loan details |
| GET | /books/search?q=Python | Search books |

## Run tests

```bash
python -m pytest tests/ -v
```

GitHub Actions runs the same test command on pushes and pull requests targeting `main`.

See [DEPLOY.md](DEPLOY.md) for setup and deployment notes.
