# StockGuard architecture

## Application shape
StockGuard is a modular monolith: one FastAPI application and one PostgreSQL database, with domain boundaries inside the codebase.

## Request path
1. React sends a request through Axios.
2. FastAPI routes it to a domain router.
3. Dependencies authenticate the JWT and enforce the caller's role.
4. A domain service validates business rules and performs database work.
5. SQLAlchemy commits state changes and corresponding stock movement rows atomically.
6. The API returns the persisted result.

## Domain modules
- Users and auth: credentials, password hashes, JWT creation and role checks.
- Products: SKU catalogue, categories and minimum-stock thresholds.
- Warehouses: physical location metadata and active state.
- Inventory: per-product/per-warehouse balance and movement history.
- Suppliers and purchase orders: procurement and partial/full receiving.
- Transfers: warehouse-to-warehouse stock hand-off lifecycle.
- Analytics: read-only operational overview and low-stock calculations.

## Data integrity and concurrency
- Unique constraints prevent duplicate product/warehouse balances and duplicate line items.
- Check constraints prevent negative stock, invalid reservations, invalid workflow states and non-positive movement quantities.
- Stock mutations lock relevant inventory rows with SELECT FOR UPDATE.
- Purchase-order receiving locks the order and its lines before checking cumulative received quantities.
- Transfer dispatch locks the transfer and source balances in stable product order.
- Inventory changes and ledger rows are committed atomically.
- Transfer dispatch records outbound movement; receipt records inbound movement.

## Scope boundary
Authorization is role-based across the application. Warehouse-specific user assignments and location-scoped authorization are not implemented. The MVP does not add a cache, event bus or background worker without a measured need.
