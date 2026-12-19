# StockGuard — Architecture

## Architectural style

StockGuard uses a modular monolith: one deployable FastAPI application and one PostgreSQL database. Business domains have clear boundaries, but the application avoids distributed services until there is a measurable reason to introduce them.

## Backend dependency direction

HTTP request → API router → application service → SQLAlchemy session and query → PostgreSQL.

- Router: request parsing, response codes and dependency injection.
- Schema: input and output validation.
- Service: business rules and transaction coordination.
- Model: persisted data and relationships.

Keep business decisions out of route handlers. Add repository abstractions only where they provide a clear benefit.

## Domain boundaries

| Domain | Responsibility |
|---|---|
| auth / users | Login, password verification, roles and user records |
| products | Product catalogue, SKU and category data |
| warehouses | Warehouse details and status |
| inventory | Per-warehouse quantities and stock rules |
| suppliers | Supplier records |
| purchase_orders | Ordering and receiving from suppliers |
| transfers | Moving stock between warehouses |
| analytics | Read-only operational summaries and low-stock reporting |

## Inventory invariants

- Inventory is tracked per product and warehouse.
- On-hand quantity and reserved quantity are distinct.
- Available quantity = on-hand quantity - reserved quantity.
- Quantities cannot be reduced below zero or below the reserved amount.
- Every committed stock change has a corresponding movement record.
- Related quantity and movement writes succeed or fail together.

## Transaction and concurrency expectations

Receiving purchase-order items, adjusting stock, reserving stock, and transferring stock are multi-step operations. They use database transactions.

Concurrent updates are protected at the database level. Application-side read-then-write checks alone are insufficient. PostgreSQL row locking is used for stock-changing operations.

## Frontend principles

The interface uses light surfaces, restrained navy and blue accents, clear typography, subtle borders and compact data tables. It should prioritize useful density and real workflows over decorative gradients or oversized cards.

## Quality gates

A feature is ready when its business rules are implemented, relevant tests pass, authorization is checked, failure cases are handled, and its user-facing behavior is connected to the real API.
