from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.inventory.models import Inventory, MovementType, StockMovement
from app.modules.products.models import Product
from app.modules.transfers.models import StockTransfer, StockTransferItem
from app.modules.transfers.schemas import TransferCreate
from app.modules.warehouses.models import Warehouse


class TransferNotFoundError(Exception):
    pass


class TransferConflictError(Exception):
    pass


def create_transfer(db: Session, payload: TransferCreate, requested_by: int) -> StockTransfer:
    source = db.get(Warehouse, payload.source_warehouse_id)
    destination = db.get(Warehouse, payload.destination_warehouse_id)
    if source is None or destination is None or not source.is_active or not destination.is_active:
        raise TransferNotFoundError("Source or destination warehouse does not exist or is inactive.")
    product_ids = [item.product_id for item in payload.items]
    products = list(db.scalars(select(Product).where(
        Product.id.in_(product_ids), Product.is_active.is_(True)
    )))
    if len(products) != len(product_ids):
        raise TransferNotFoundError("One or more products do not exist or are inactive.")

    transfer = StockTransfer(
        transfer_number=payload.transfer_number.strip().upper(),
        source_warehouse_id=payload.source_warehouse_id,
        destination_warehouse_id=payload.destination_warehouse_id,
        notes=payload.notes,
        requested_by=requested_by,
        status="requested",
    )
    db.add(transfer)
    try:
        db.flush()
        for item in payload.items:
            db.add(StockTransferItem(
                transfer_id=transfer.id,
                product_id=item.product_id,
                quantity=item.quantity,
            ))
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise TransferConflictError("A transfer with this number already exists.") from exc
    except Exception:
        db.rollback()
        raise
    db.refresh(transfer)
    return transfer


def get_transfer(db: Session, transfer_id: int) -> StockTransfer:
    transfer = db.scalar(select(StockTransfer).where(StockTransfer.id == transfer_id))
    if transfer is None:
        raise TransferNotFoundError("Transfer not found.")
    return transfer


def list_transfers(db: Session) -> list[StockTransfer]:
    return list(db.scalars(select(StockTransfer).order_by(StockTransfer.created_at.desc())))


def approve_transfer(db: Session, transfer_id: int, approved_by: int) -> StockTransfer:
    transfer = db.scalar(select(StockTransfer).where(StockTransfer.id == transfer_id).with_for_update())
    if transfer is None:
        raise TransferNotFoundError("Transfer not found.")
    if transfer.status != "requested":
        raise TransferConflictError("Only requested transfers can be approved.")
    transfer.status = "approved"
    transfer.approved_by = approved_by
    db.commit()
    db.refresh(transfer)
    return transfer


def dispatch_transfer(db: Session, transfer_id: int, performed_by: int) -> StockTransfer:
    transfer = db.scalar(select(StockTransfer).where(StockTransfer.id == transfer_id).with_for_update())
    if transfer is None:
        raise TransferNotFoundError("Transfer not found.")
    if transfer.status != "approved":
        raise TransferConflictError("Only approved transfers can be dispatched.")
    items = list(db.scalars(
        select(StockTransferItem).where(StockTransferItem.transfer_id == transfer_id)
        .order_by(StockTransferItem.product_id).with_for_update()
    ))
    balances: dict[int, Inventory] = {}
    for item in items:
        balance = db.scalar(select(Inventory).where(
            Inventory.product_id == item.product_id,
            Inventory.warehouse_id == transfer.source_warehouse_id,
        ).with_for_update())
        if balance is None or balance.on_hand - balance.reserved < item.quantity:
            db.rollback()
            raise TransferConflictError(f"Insufficient available stock for product {item.product_id}.")
        balances[item.product_id] = balance
    for item in items:
        balance = balances[item.product_id]
        balance.on_hand -= item.quantity
        db.add(StockMovement(
            inventory_id=balance.id, movement_type=MovementType.TRANSFER_OUT.value,
            quantity=item.quantity, reference_type="stock_transfer", reference_id=transfer.id,
            note=f"Dispatched {transfer.transfer_number}", performed_by=performed_by,
        ))
    transfer.status = "dispatched"
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(transfer)
    return transfer


def receive_transfer(db: Session, transfer_id: int, performed_by: int) -> StockTransfer:
    transfer = db.scalar(select(StockTransfer).where(StockTransfer.id == transfer_id).with_for_update())
    if transfer is None:
        raise TransferNotFoundError("Transfer not found.")
    if transfer.status != "dispatched":
        raise TransferConflictError("Only dispatched transfers can be received.")
    items = list(db.scalars(
        select(StockTransferItem).where(StockTransferItem.transfer_id == transfer_id)
        .order_by(StockTransferItem.product_id).with_for_update()
    ))
    for item in items:
        db.execute(insert(Inventory).values(
            product_id=item.product_id, warehouse_id=transfer.destination_warehouse_id,
            on_hand=Decimal("0"), reserved=Decimal("0"),
        ).on_conflict_do_nothing(index_elements=["product_id", "warehouse_id"]))
        balance = db.scalar(select(Inventory).where(
            Inventory.product_id == item.product_id,
            Inventory.warehouse_id == transfer.destination_warehouse_id,
        ).with_for_update())
        if balance is None:
            db.rollback()
            raise TransferConflictError("Unable to create destination inventory balance.")
        balance.on_hand += item.quantity
        db.add(StockMovement(
            inventory_id=balance.id, movement_type=MovementType.TRANSFER_IN.value,
            quantity=item.quantity, reference_type="stock_transfer", reference_id=transfer.id,
            note=f"Received {transfer.transfer_number}", performed_by=performed_by,
        ))
    transfer.status = "received"
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    db.refresh(transfer)
    return transfer


def cancel_transfer(db: Session, transfer_id: int) -> StockTransfer:
    transfer = db.scalar(select(StockTransfer).where(StockTransfer.id == transfer_id).with_for_update())
    if transfer is None:
        raise TransferNotFoundError("Transfer not found.")
    if transfer.status not in {"requested", "approved"}:
        raise TransferConflictError("Only requested or approved transfers can be cancelled.")
    transfer.status = "cancelled"
    db.commit()
    db.refresh(transfer)
    return transfer
