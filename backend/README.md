# StockGuard backend

## Requirements

- Python 3.11 or newer
- PostgreSQL 15 or newer

## Setup

Run these commands from the `backend` directory.

### Windows PowerShell

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Create a PostgreSQL database named `stockguard`, or update `DATABASE_URL` in `.env` to match your local database credentials.

### Run the API

```powershell
uvicorn app.main:app --reload
```

- Health endpoint: http://127.0.0.1:8000/health
- Interactive API docs: http://127.0.0.1:8000/docs

### Run tests

```powershell
pytest -q
```

## Notes

- Keep real credentials in the untracked `.env` file.
- Commit changes to `.env.example`, never to `.env`.
- The health endpoint currently checks that the API process responds. It does not yet verify database connectivity.
- Database schema creation and changes will be handled with Alembic migrations, not `create_all()` at application startup.
