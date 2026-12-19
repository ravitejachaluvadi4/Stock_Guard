from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.modules.inventory.models import Inventory, MovementType, StockMovement
from app.modules.inventory.schemas import InventoryAdjustmentCreate, InventoryQuantityAction
from app.modules.products.models import Product
from app.modules.warehouses.models import Warehouse


class InventoryNotFoundError(Exception):
    pass


class InsufficientStockError(Exception):
    pass


class InvalidAdjustmentError(Exception):
    pass


def list_inventory(
    db: Session,
    *,
    warehouse_id: int | None,
    product_id: int | None,
    limit: int,
    offset: int,
) -> tuple[list[Inventory], int]:
    statement = select(Inventory)
    count_statement = select(func.count()).select_from(Inventory)
    if warehouse_id is not None:
        statement = statement.where(Inventory.warehouse_id == warehouse_id)
        count_statement = count_statement.where(Inventory.warehouse_id == warehouse_id)
    if product_id is not None:
        statement = statement.where(Inventory.product_id == product_id)
        count_statement = count_statement.where(Inventory.product_id == product_id)
    total = db.scalar(count_statement) or 0
    rows = list(
        db.scalars(
            statement.order_by(Inventory.warehouse_id, Inventory.product_id)
            .limit(limit).offset(offset)
        )
    )
    return rows, total


def _get_locked_inventory(
    db: Session, product_id: int, warehouse_id: int
) -> Inventory:
    row = db.scalar(
        select(Inventory)
        .where(
            Inventory.product_id == product_id,
            Inventory.warehouse_id == warehouse_id,
        )
        .with_for_update()
    )
    if row is None:
        raise InventoryNotFoundError("No inventory balance exists for this product and warehouse.")
    return row


def _record_movement(
    db: Session,
    *,
    inventory: Inventory,
    movement_type: MovementType,
    quantity: Decimal,
    note: str,
    performed_by: int,
) -> None:
    db.add(
        StockMovement(
            inventory_id=inventory.id,
            movement_type=movement_type.value,
            quantity=quantity,
            note=note.strip(),
            performed_by=performed_by,
        )
    )


def adjust_stock(
    db: Session, payload: InventoryAdjustmentCreate, performed_by: int
) -> Inventory:
    delta = payload.quantity_delta
    if delta == 0:
        raise InvalidAdjustmentError("Adjustment quantity cannot be zero.")

    product = db.get(Product, payload.product_id)
    warehouse = db.get(Warehouse, payload.warehouse_id)
    if product is None or not product.is_active:
        raise InventoryNotFoundError("Product not found or inactive.")
    if warehouse is None or not warehouse.is_active:
        raise InventoryNotFoundError("Warehouse not found or inactive.")

    db.execute(
        insert(Inventory)
        .values(
            product_id=payload.product_id,
            warehouse_id=payload.warehouse_id,
            on_hand=Decimal("0"),
            reserved=Decimal("0"),
        )
        .on_conflict_do_nothing(index_elements=["product_id", "warehouse_id"])
    )
    inventory = _get_locked_inventory(db, payload.product_id, payload.warehouse_id)
    new_on_hand = inventory.on_hand + delta
    if new_on_hand < inventory.reserved:
        db.rollback()
        raise InsufficientStockError(
            "Adjustment would reduce on-hand stock below the reserved quantity."
        )
    inventory.on_hand = new_on_hand
    movement_type = (
        MovementType.ADJUSTMENT_IN if delta > 0 else MovementType.ADJUSTMENT_OUT
    )
    _record_movement(
        db, inventory=inventory, movement_type=movement_type,
        quantity=abs(delta), note=payload.note, performed_by=performed_by
    )
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(inventory)
    return inventory


def issue_stock(db: Session, payload: InventoryQuantityAction, performed_by: int) -> Inventory:
    inventory = _get_locked_inventory(db, payload.product_id, payload.warehouse_id)
    if inventory.on_hand - inventory.reserved < payload.quantity:
        db.rollback()
        raise InsufficientStockError("Insufficient available stock to issue this quantity.")
    inventory.on_hand -= payload.quantity
    _record_movement(
        db, inventory=inventory, movement_type=MovementType.ISSUE,
        quantity=payload.quantity, note=payload.note, performed_by=performed_by
    )
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(inventory)
    return inventory


def reserve_stock(db: Session, payload: InventoryQuantityAction, performed_by: int) -> Inventory:
    inventory = _get_locked_inventory(db, payload.product_id, payload.warehouse_id)
    if inventory.on_hand - inventory.reserved < payload.quantity:
        db.rollback()
        raise InsufficientStockError("Insufficient available stock to reserve this quantity.")
    inventory.reserved += payload.quantity
    _record_movement(
        db, inventory=inventory, movement_type=MovementType.RESERVATION,
        quantity=payload.quantity, note=payload.note, performed_by=performed_by
    )
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(inventory)
    return inventory


def release_reservation(
    db: Session, payload: InventoryQuantityAction, performed_by: int
) -> Inventory:
    inventory = _get_locked_inventory(db, payload.product_id, payload.warehouse_id)
    if inventory.reserved < payload.quantity:
        db.rollback()
        raise InsufficientStockError("Release quantity exceeds the reserved quantity.")
    inventory.reserved -= payload.quantity
    _record_movement(
        db, inventory=inventory, movement_type=MovementType.RELEASE,
        quantity=payload.quantity, note=payload.note, performed_by=performed_by
    )
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(inventory)
    return inventory


def list_movements(
    db: Session, *, inventory_id: int | None, limit: int, offset: int
) -> tuple[list[StockMovement], int]:
    statement = select(StockMovement)
    count_statement = select(func.count()).select_from(StockMovement)
    if inventory_id is not None:
        statement = statement.where(StockMovement.inventory_id == inventory_id)
        count_statement = count_statement.where(StockMovement.inventory_id == inventory_id)
    total = db.scalar(count_statement) or 0
    rows = list(
        db.scalars(
            statement.order_by(StockMovement.created_at.desc(), StockMovement.id.desc())
            .limit(limit).offset(offset)
        )
    )
    return rows, total
