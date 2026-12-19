from decimal import Decimal
from pydantic import BaseModel

class LowStockItem(BaseModel):
    product_id: int
    sku: str
    product_name: str
    warehouse_id: int
    warehouse_name: str
    on_hand: Decimal
    reserved: Decimal
    available: Decimal
    minimum_stock: Decimal

class OverviewResponse(BaseModel):
    active_products: int
    active_warehouses: int
    total_units_on_hand: Decimal
    low_stock_lines: int
    pending_purchase_orders: int
    in_transit_transfers: int
    low_stock_items: list[LowStockItem]
