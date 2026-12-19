# StockGuard

A practical inventory and warehouse management platform built around reliable stock operations.

StockGuard is being developed as a **modular monolith**. The first release focuses on correct inventory workflows, clear domain boundaries, and a clean, usable interface—not unnecessary infrastructure.

## Product scope

- Product catalogue with unique SKUs, categories, and stock thresholds
- Multiple warehouses and warehouse-level inventory
- Stock receipts, issues, adjustments, and movement history
- Supplier and purchase-order workflows, including partial receiving
- Inter-warehouse stock transfers
- Role-based access for business and warehouse teams
- Operational alerts and inventory reporting

## Architecture

The backend is one FastAPI application, organized by business domain. Routes handle HTTP concerns, services enforce business rules, and database access is kept separate from those rules.

The frontend is a React application with reusable page layouts, forms, tables, and feedback states.

```text
Stock_Guard/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   └── modules/
│   └── tests/
├── frontend/
└── docs/
```

This is the intended structure; modules will be introduced as their features are implemented.

## Planned stack

| Layer | Technology |
|---|---|
| API | Python, FastAPI, Pydantic |
| Data access | SQLAlchemy, Alembic |
| Database | PostgreSQL |
| Testing | Pytest |
| Web app | React, Vite, JavaScript |
| Forms and HTTP | Formik, Yup, Axios |
| UI | Plain CSS, Lucide React |

## Engineering principles

1. Every stock-changing operation must be traceable through a stock movement.
2. Available stock is calculated as on-hand stock minus reserved stock.
3. Inventory must never become negative through a valid API operation.
4. Multi-step workflows such as purchase-order receiving and transfers must be transactional.
5. Authorization is enforced at the API boundary and within relevant business operations.
6. Important edge cases are covered by automated tests.
7. UI actions must be functional and backed by real application behavior.

## Development approach

Work is delivered in small, verifiable increments:

1. Backend foundation and configuration
2. Database setup and health endpoint
3. Authentication and authorization
4. Product and warehouse catalogue
5. Inventory and stock movement workflows
6. Suppliers and purchase orders
7. Transfers, alerts, and analytics
8. React interface, integration, testing, and deployment

## Local development

Setup instructions will be added with the first runnable backend and frontend milestones. Do not commit credentials or production environment files. Use local environment variables and an untracked `.env` file.

## Project status

**Status:** Initial repository setup.

Features are not considered complete until implemented, tested, and documented.
