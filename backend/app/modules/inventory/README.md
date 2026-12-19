# Inventory module

Inventory is tracked for each product/warehouse pair.

- `on_hand`: physical quantity recorded at the warehouse.
- `reserved`: quantity committed to an operation but not yet issued.
- `available`: `on_hand - reserved`; calculated for API responses, not stored as a second mutable value.

Stock adjustments create a stock movement in the same database transaction as the balance update. A row-level lock serializes concurrent adjustments to the same product/warehouse balance. Database check constraints provide a second line of defence against negative or invalid balances.

The current adjustment endpoint is an administrative correction workflow. Receipts, issues, reservations, releases, purchase-order receiving, and transfers will be implemented as explicit business operations rather than allowing callers to edit balances directly.
