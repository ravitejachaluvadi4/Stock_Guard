# StockGuard — Initial Architecture

## Architectural style

Start with a modular monolith: one deployable FastAPI application and one PostgreSQL database. Business domains have clear boundaries, but we avoid distributed services until there is a measurable reason to introduce them.

## Backend dependency direction

```text
HTTP request
    ↓
API router
    ↓
Application service
    ↓
Repository / SQLAlchemy session
    ↓
PostgreSQL
```

- **Router:** request parsing, response codes, dependency injection.
- **Schema:** input and output validation.
- **Service:** business rules and transaction coordination.
- **Repository:** focused database queries when they improve separation or reuse.
- **Model:** persisted data and relationships.

Keep business decisions out of route handlers. Do not create an abstraction for every trivial query; add repositories where they provide a clear benefit.

## Initial domain boundaries

| Domain | Responsibility |
|---|---|
| auth | Login, password verification, token creation |
| users | User profiles, roles, warehouse assignments |
| products | Product catalogue, SKU and category data |
| warehouses | Warehouse details and staff assignment |
| inventory | Per-warehouse quantities and stock rules |
| stock_movements | Immutable audit trail for stock changes |
| suppliers | Supplier records |
| purchase_orders | Ordering and receiving from suppliers |
| transfers | Moving stock between warehouses |
| notifications | Low-stock and operational alerts |
| analytics | Read-only operational summaries |

Domains will be added incrementally. The initial runnable backend does not need to contain empty implementations of every domain.

## Inventory invariants

- Inventory is tracked per product and warehouse.
- On-hand quantity and reserved quantity are distinct.
- Available quantity = on-hand quantity - reserved quantity.
- Quantities cannot be reduced below zero.
- Every committed stock change has a corresponding movement record.
- Related quantity and movement writes succeed or fail together.

## Transaction and concurrency expectations

Receiving purchase-order items, adjusting stock, reserving stock, and transferring stock are multi-step operations. They must use database transactions.

Concurrent updates must be protected at the database level. Application-side read-then-write checks alone are insufficient. PostgreSQL row locking or carefully designed atomic updates will be selected for each workflow and covered by tests.

## Frontend principles

The interface should feel like a considered operations tool:

- Quiet light surfaces, restrained navy and blue accents, and clear typography.
- Consistent spacing, subtle borders, and compact data tables.
- Clear hierarchy and useful density; avoid oversized cards and decorative gradients.
- Realistic sample records, meaningful empty/loading/error states, and clear confirmations.
- No decorative controls or charts that imply functionality that does not exist.

The visual system should be implemented consistently rather than redesigned independently on every page.

## Quality gates

A feature is ready when its business rules are implemented, relevant tests pass, authorization is checked, failure cases are handled, and its user-facing behavior is connected to the real API.
