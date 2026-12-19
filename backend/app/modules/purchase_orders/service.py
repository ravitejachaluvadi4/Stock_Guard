from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.inventory.models import Inventory, MovementType, StockMovement
from app.modules.products.models import Product
from app.modules.purchase_orders.models import PurchaseOrder, PurchaseOrderItem
from app.modules.purchase_orders.schemas import PurchaseOrderCreate, ReceivePurchaseOrderRequest
from app.modules.suppliers.models import Supplier
from app.modules.warehouses.models import Warehouse


class PurchaseOrderNotFoundError(Exception):
    pass


class PurchaseOrderConflictError(Exception):
    pass


def create_purchase_order(
    db: Session, payload: PurchaseOrderCreate, created_by: int
) -> PurchaseOrder:
    supplier = db.get(Supplier, payload.supplier_id)
    warehouse = db.get(Warehouse, payload.warehouse_id)
    if supplier is None or not supplier.is_active:
        raise PurchaseOrderNotFoundError("Supplier not found or inactive.")
    if warehouse is None or not warehouse.is_active:
        raise PurchaseOrderNotFoundError("Warehouse not found or inactive.")

    product_ids = [item.product_id for item in payload.items]
    products = list(
        db.scalars(
            select(Product).where(
                Product.id.in_(product_ids), Product.is_active.is_(True)
            )
        )
    )
    if len(products) != len(product_ids):
        raise PurchaseOrderNotFoundError("One or more products do not exist or are inactive.")

    order = PurchaseOrder(
        order_number=payload.order_number.strip().upper(),
        supplier_id=payload.supplier_id,
        warehouse_id=payload.warehouse_id,
        expected_date=payload.expected_date,
        notes=payload.notes,
        created_by=created_by,
        status="draft",
    )
    db.add(order)
    db.flush()

    for item in payload.items:
        db.add(
            PurchaseOrderItem(
                purchase_order_id=order.id,
                product_id=item.product_id,
                ordered_quantity=item.ordered_quantity,
                unit_cost=item.unit_cost,
                received_quantity=Decimal("0"),
            )
        )

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise PurchaseOrderConflictError(
            "A purchase order with this number already exists."
        ) from exc
    except Exception:
        db.rollback()
        raise
    db.refresh(order)
    return order


def get_purchase_order(db: Session, order_id: int) -> PurchaseOrder:
    order = db.scalar(select(PurchaseOrder).where(PurchaseOrder.id == order_id))
    if order is None:
        raise PurchaseOrderNotFoundError("Purchase order not found.")
    return order


def list_purchase_orders(db: Session) -> list[PurchaseOrder]:
    return list(
        db.scalars(
            select(PurchaseOrder).order_by(PurchaseOrder.created_at.desc())
        )
    )


def submit_purchase_order(db: Session, order_id: int) -> PurchaseOrder:
    order = db.scalar(
        select(PurchaseOrder)
        .where(PurchaseOrder.id == order_id)
        .with_for_update()
    )
    if order is None:
        raise PurchaseOrderNotFoundError("Purchase order not found.")
    if order.status != "draft":
        raise PurchaseOrderConflictError("Only draft purchase orders can be submitted.")

    order.status = "submitted"
    db.commit()
    db.refresh(order)
    return order


def receive_purchase_order(
    db: Session,
    order_id: int,
    payload: ReceivePurchaseOrderRequest,
    performed_by: int,
) -> PurchaseOrder:
    order = db.scalar(
        select(PurchaseOrder)
        .where(PurchaseOrder.id == order_id)
        .with_for_update()
    )
    if order is None:
        raise PurchaseOrderNotFoundError("Purchase order not found.")
    if order.status not in {"submitted", "partially_received"}:
        raise PurchaseOrderConflictError(
            "Only submitted or partially received purchase orders can be received."
        )

    requested_item_ids = [entry.item_id for entry in payload.items]
    order_items = list(
        db.scalars(
            select(PurchaseOrderItem)
            .where(
                PurchaseOrderItem.purchase_order_id == order_id,
                PurchaseOrderItem.id.in_(requested_item_ids),
            )
            .with_for_update()
        )
    )
    items_by_id = {item.id: item for item in order_items}
    if len(items_by_id) != len(requested_item_ids):
        raise PurchaseOrderNotFoundError(
            "One or more purchase-order items do not belong to this order."
        )

    for receipt in payload.items:
        item = items_by_id[receipt.item_id]
        if item.received_quantity + receipt.quantity > item.ordered_quantity:
            raise PurchaseOrderConflictError(
                f"Received quantity would exceed ordered quantity for item {item.id}."
            )

    for receipt in payload.items:
        item = items_by_id[receipt.item_id]
        db.execute(
            insert(Inventory)
            .values(
                product_id=item.product_id,
                warehouse_id=order.warehouse_id,
                on_hand=Decimal("0"),
                reserved=Decimal("0"),
            )
            .on_conflict_do_nothing(
                index_elements=["product_id", "warehouse_id"]
            )
        )
        inventory = db.scalar(
            select(Inventory)
            .where(
                Inventory.product_id == item.product_id,
                Inventory.warehouse_id == order.warehouse_id,
            )
            .with_for_update()
        )
        if inventory is None:
            db.rollback()
            raise PurchaseOrderConflictError("Unable to create inventory balance.")

        inventory.on_hand += receipt.quantity
        item.received_quantity += receipt.quantity
        db.add(
            StockMovement(
                inventory_id=inventory.id,
                movement_type=MovementType.RECEIPT.value,
                quantity=receipt.quantity,
                reference_type="purchase_order",
                reference_id=order.id,
                note=f"Received against {order.order_number}",
                performed_by=performed_by,
            )
        )

    db.flush()
    all_items = list(
        db.scalars(
            select(PurchaseOrderItem).where(
                PurchaseOrderItem.purchase_order_id == order_id
            )
        )
    )
    order.status = (
        "received"
        if all(item.received_quantity == item.ordered_quantity for item in all_items)
        else "partially_received"
    )

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(order)
    return order


def cancel_purchase_order(db: Session, order_id: int) -> PurchaseOrder:
    order = db.scalar(
        select(PurchaseOrder)
        .where(PurchaseOrder.id == order_id)
        .with_for_update()
    )
    if order is None:
        raise PurchaseOrderNotFoundError("Purchase order not found.")
    if order.status not in {"draft", "submitted"}:
        raise PurchaseOrderConflictError(
            "Only draft or submitted purchase orders can be cancelled."
        )
    order.status = "cancelled"
    db.commit()
    db.refresh(order)
    return order
