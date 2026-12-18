# Deployment and setup

## Fresh clone

```bash
git clone https://github.com/himanshuyt/shelfspace-library-lending-service.git
cd shelfspace-library-lending-service
python -m venv .venv
```

Activate the environment.

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install and test:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pytest tests/ -v
```

## Run locally

For the default in-memory configuration:

```bash
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

For SQLite on Windows PowerShell:

```powershell
$env:STORE_TYPE="sqlite"
python -m uvicorn app:app --host 0.0.0.0 --port 8000
```

For SQLite on macOS/Linux:

```bash
STORE_TYPE=sqlite python -m uvicorn app:app --host 0.0.0.0 --port 8000
```

Set `DATABASE_PATH` if the SQLite file should be stored somewhere other than `shelfspace.db`.

## Health check

Request:

```http
GET /health
```

A reachable SQLite database returns HTTP 200:

```json
{"status": "healthy"}
```

If SQLite cannot be reached, the endpoint returns HTTP 503.

## Hosted deployment

Use a Python 3.10+ environment, install dependencies with `python -m pip install -r requirements.txt`, and start the service with:

```bash
python -m uvicorn app:app --host 0.0.0.0 --port $PORT
```

Set `STORE_TYPE=sqlite` when using SQLite. The filesystem of some free hosting services is temporary, so use a persistent disk and set `DATABASE_PATH` to its mount path if database data must survive restarts. The in-memory mode is suitable only for temporary/demo use because data resets when the process restarts.
