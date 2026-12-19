# Operational analytics

The overview endpoint derives its metrics from the operational tables: active products and warehouses, total on-hand units, low-stock product/warehouse balances, purchase orders awaiting receipt, and transfers currently dispatched.

Low stock is calculated per warehouse as available quantity (on-hand minus reserved) less than or equal to the product's configured minimum stock. No analytics values are stored separately; they are recalculated from current inventory data.
