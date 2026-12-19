# Inventory operations

The inventory API supports controlled adjustments, issues, reservations, reservation releases, and movement history.

- Adjustments can add or remove physical stock, but cannot reduce on-hand below reserved.
- Issues reduce on-hand only when sufficient unreserved stock is available.
- Reservations increase reserved quantity only when available stock is sufficient.
- Releases cannot exceed the currently reserved quantity.
- Each successful operation writes its movement ledger record in the same transaction as the balance update.
- Mutations lock the product/warehouse inventory row to serialize concurrent operations.
