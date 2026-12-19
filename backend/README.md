# StockGuard backend

Requires Python 3.11+ and PostgreSQL 15+.

## Setup (Windows PowerShell)

    cd backend
    py -3 -m venv .venv
    .venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    Copy-Item .env.example .env

Create a PostgreSQL database named stockguard. Set DATABASE_URL and a strong JWT_SECRET_KEY in .env.

## Run and migrate

    alembic upgrade head
    python -m scripts.create_admin
    uvicorn app.main:app --reload

- Health: http://127.0.0.1:8000/health
- API documentation: http://127.0.0.1:8000/docs
- Tests: pytest -q

## Implemented areas

Authentication and roles; product and category catalogue; warehouses; stock balances, adjustments, issues, reservations, releases and movement history; suppliers; purchase orders with partial/full receiving; stock transfers with approval, dispatch and receiving; and read-only operational analytics. An idempotent demo-data script is available for local presentations.

Stock-changing workflows use database transactions and row-level locking. Every successful stock mutation writes a corresponding movement record in the same transaction. The analytics overview derives low-stock balances from available quantity compared with each product's configured minimum stock.
