from decimal import Decimal
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.modules.inventory.models import Inventory
from app.modules.products.models import Product
from app.modules.purchase_orders.models import PurchaseOrder
from app.modules.transfers.models import StockTransfer
from app.modules.warehouses.models import Warehouse
from app.modules.analytics.schemas import LowStockItem, OverviewResponse

def get_overview(db: Session) -> OverviewResponse:
    active_products = db.scalar(select(func.count(Product.id)).where(Product.is_active.is_(True))) or 0
    active_warehouses = db.scalar(select(func.count(Warehouse.id)).where(Warehouse.is_active.is_(True))) or 0
    total_units = db.scalar(select(func.coalesce(func.sum(Inventory.on_hand), 0))) or Decimal("0")
    low_stock_query = (
        select(Inventory, Product, Warehouse)
        .join(Product, Product.id == Inventory.product_id)
        .join(Warehouse, Warehouse.id == Inventory.warehouse_id)
        .where(Product.is_active.is_(True), Warehouse.is_active.is_(True),
               (Inventory.on_hand - Inventory.reserved) <= Product.minimum_stock)
        .order_by((Inventory.on_hand - Inventory.reserved), Product.name)
    )
    low_rows = db.execute(low_stock_query).all()
    low_items = [
        LowStockItem(
            product_id=inventory.product_id, sku=product.sku, product_name=product.name,
            warehouse_id=inventory.warehouse_id, warehouse_name=warehouse.name,
            on_hand=inventory.on_hand, reserved=inventory.reserved,
            available=inventory.on_hand - inventory.reserved,
            minimum_stock=product.minimum_stock,
        )
        for inventory, product, warehouse in low_rows
    ]
    pending_orders = db.scalar(
        select(func.count(PurchaseOrder.id)).where(
            PurchaseOrder.status.in_([ "submitted", "partially_received" ])
        )
    ) or 0
    in_transit = db.scalar(
        select(func.count(StockTransfer.id)).where(StockTransfer.status == "dispatched")
    ) or 0
    return OverviewResponse(
        active_products=active_products, active_warehouses=active_warehouses,
        total_units_on_hand=total_units, low_stock_lines=len(low_items),
        pending_purchase_orders=pending_orders, in_transit_transfers=in_transit,
        low_stock_items=low_items,
    )
