# Suppliers and purchase orders

Suppliers are reusable records. Purchase orders begin as drafts and follow:

`draft → submitted → partially_received → received`

Draft and submitted orders may be cancelled. Receiving is permitted only after submission. Receipts may be partial, but cumulative received quantities cannot exceed ordered quantities.

Receipt processing locks the purchase-order row and affected order lines. Inventory balances are safely created and locked before quantity changes. Each receipt creates a stock-movement ledger row in the same transaction. If any part fails, the transaction rolls back the entire receipt.

The API does not expose generic endpoints for directly changing received quantities or purchase-order status.
