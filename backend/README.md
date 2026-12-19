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

### Create the first administrator

After applying database migrations, run:

```powershell
python -m scripts.create_admin
```

The command prompts for the administrator's name, email, and password. It stores only a password hash.

### Authentication endpoints

- `POST /api/v1/auth/login` — exchange email and password for an access token.
- `GET /api/v1/auth/me` — return the authenticated user's profile.

Send the token on protected requests using the `Authorization: Bearer <token>` header.

### Run tests

```powershell
pytest -q
```

### Database migrations

From the `backend` directory, after PostgreSQL is running and `.env` contains a valid `DATABASE_URL`:

```powershell
alembic upgrade head
```

When ORM models are added, generate a migration with:

```powershell
alembic revision --autogenerate -m "describe the schema change"
```

Review every generated migration before applying it. Autogeneration is a starting point, not a substitute for checking constraints, indexes, and data migration behavior.

## Notes

- Keep real credentials in the untracked `.env` file.
- Commit changes to `.env.example`, never to `.env`.
- The health endpoint currently checks that the API process responds. It does not yet verify database connectivity.
- Database schema creation and changes will be handled with Alembic migrations, not `create_all()` at application startup.
