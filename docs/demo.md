# StockGuard demo walkthrough

## Prepare the demo workspace

1. Start PostgreSQL and create the stockguard database.
2. Follow the backend setup instructions and run database migrations.
3. Create the first administrator account.
4. Run the idempotent sample-data command:

       python -m scripts.seed_demo

5. Start the API and frontend, then sign in using the administrator account you created.

The sample data creates two Bengaluru warehouses, an electronics category, a demo supplier and three products. Opening stock is placed in Bengaluru Central; Bengaluru North is ready as the destination for a transfer walkthrough. The wireless mouse is deliberately below its minimum stock threshold so the low-stock dashboard has a visible example. Opening stock is recorded in the stock movement ledger.

## Suggested walkthrough

1. **Overview:** show active product and warehouse counts, total on-hand units, low-stock lines, pending purchase orders and transfers in transit.
2. **Products:** explain SKU uniqueness, category association and per-product minimum stock.
3. **Inventory:** compare on-hand, reserved and available quantities. Show the recent stock movement ledger.
4. **Stock controls:** perform an adjustment, reserve units, release a reservation and issue stock. Explain why available quantity cannot fall below zero.
5. **Purchase orders:** create an order for an active supplier and warehouse, submit it, receive part of a line, then receive the remaining quantity. Explain that each receipt updates inventory and writes a receipt movement in one transaction.
6. **Transfers:** create a transfer between two active warehouses, approve it, dispatch it and receive it. Explain that dispatch reduces source stock and receipt increases destination stock, with movements recorded at both ends.
7. **Access control:** show that users are created by a business administrator and assigned application roles.

## Engineering points to explain

- The application is a modular monolith, not a distributed microservice system.
- Routers handle HTTP; services own business rules and transaction boundaries.
- SQLAlchemy sessions are injected per request and closed after the request.
- PostgreSQL row locks protect stock-changing workflows from concurrent updates.
- Database constraints provide a final guard against invalid quantities and duplicate product/warehouse balances.
- Stock movements are the audit trail; they are committed atomically with the stock mutation.
- Analytics are calculated from operational tables rather than copied into a separate reporting store.

## Current scope boundary

Warehouse roles are currently role-based at the application level. Per-warehouse user assignment and location-scoped authorization are not yet implemented. The application should be described as a tested development MVP, not as production-certified software.
