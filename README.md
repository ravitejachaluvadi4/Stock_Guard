# StockGuard

A modular-monolith inventory and warehouse operations platform built with FastAPI, PostgreSQL and React.

StockGuard focuses on reliable stock workflows: quantities are tracked per product and warehouse, reserved stock is separated from on-hand stock, and every committed stock change is recorded in an auditable movement ledger.

## Current capabilities

- JWT authentication and role-based access for business admins, inventory managers, warehouse managers and warehouse staff.
- Product catalogue with unique SKUs, categories, search and stock thresholds.
- Warehouse directory and status management.
- Inventory balances with on-hand, reserved and available quantities.
- Stock adjustments, issues, reservations and releases.
- Supplier directory and purchase orders with draft, submit, partial receipt, full receipt and cancellation workflows.
- Inter-warehouse transfers with request, approval, dispatch, receipt and cancellation workflows.
- Operational analytics for low-stock balances, pending purchase orders and transfers in transit.
- React workspace with live data views and forms for the core catalogue and stock workflows.

## Architecture

The backend is one FastAPI application organized by business domain. Routers handle HTTP concerns, services enforce business rules, SQLAlchemy handles persistence and Alembic manages schema changes.

Project structure:

    Stock_Guard/
    ├── backend/
    │   ├── app/
    │   │   ├── api/
    │   │   ├── core/
    │   │   ├── db/
    │   │   └── modules/
    │   ├── alembic/
    │   ├── scripts/
    │   └── tests/
    ├── frontend/
    └── docs/

## Stack

| Layer | Technology |
|---|---|
| API | Python, FastAPI, Pydantic |
| Persistence | SQLAlchemy 2, Alembic |
| Database | PostgreSQL |
| Testing | Pytest |
| Frontend | React, Vite, JavaScript |
| Forms and HTTP | Formik, Yup, Axios |
| UI | Plain CSS, Lucide React |
| CI | GitHub Actions |

## Important invariants

1. Available quantity = on-hand quantity - reserved quantity.
2. Stock cannot be reduced below the reserved amount.
3. Every successful stock mutation writes a stock movement in the same transaction.
4. Purchase-order receiving cannot exceed the ordered quantity.
5. Transfer dispatch verifies source availability and records stock leaving the source warehouse.
6. Transfer receiving adds the same quantity at the destination warehouse.
7. Multi-step operations use database transactions and row-level locking to protect concurrent updates.

## Local setup

See the backend and frontend README files for setup instructions. The suggested presentation flow is documented in docs/demo.md. Do not commit environment files or production credentials.

## Project status

Core backend modules, database migrations, a connected React workspace and CI checks are in place. Continue validating workflows and expanding automated coverage before treating the application as production-ready.
