from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.warehouses.models import Warehouse
from app.modules.warehouses.schemas import WarehouseCreate, WarehouseUpdate


class WarehouseConflictError(Exception):
    pass


class WarehouseNotFoundError(Exception):
    pass


def create_warehouse(db: Session, payload: WarehouseCreate) -> Warehouse:
    data = payload.model_dump()
    data["code"] = data["code"].strip().upper()
    warehouse = Warehouse(**data)
    db.add(warehouse)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise WarehouseConflictError("A warehouse with this code already exists.") from exc
    db.refresh(warehouse)
    return warehouse


def list_warehouses(db: Session, include_inactive: bool = False) -> list[Warehouse]:
    statement = select(Warehouse).order_by(Warehouse.name)
    if not include_inactive:
        statement = statement.where(Warehouse.is_active.is_(True))
    return list(db.scalars(statement))


def get_warehouse(db: Session, warehouse_id: int) -> Warehouse:
    warehouse = db.get(Warehouse, warehouse_id)
    if warehouse is None:
        raise WarehouseNotFoundError("Warehouse not found.")
    return warehouse


def update_warehouse(
    db: Session, warehouse_id: int, payload: WarehouseUpdate
) -> Warehouse:
    warehouse = get_warehouse(db, warehouse_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(warehouse, field, value)
    db.commit()
    db.refresh(warehouse)
    return warehouse


def set_warehouse_active(
    db: Session, warehouse_id: int, is_active: bool
) -> Warehouse:
    warehouse = get_warehouse(db, warehouse_id)
    warehouse.is_active = is_active
    db.commit()
    db.refresh(warehouse)
    return warehouse
