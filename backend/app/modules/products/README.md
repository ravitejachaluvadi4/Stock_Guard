# Products module

The product catalogue owns product and category records.

- SKUs are normalized to uppercase and unique in PostgreSQL.
- Product listing supports text search, active filtering, bounded pagination, and deterministic ordering.
- Product deletion is soft deletion: the product is deactivated so historical inventory references remain meaningful.
- Product and category writes are restricted to business administrators and inventory managers.

Inventory quantities are deliberately not stored on the product record. They belong to the inventory module because each product can have a different balance at each warehouse.
