from collections.abc import Generator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.modules.warehouses import models as warehouse_models  # noqa: F401
from app.modules.warehouses.schemas import WarehouseCreate, WarehouseUpdate
from app.modules.warehouses.service import (
    WarehouseConflictError,
    create_warehouse,
    list_warehouses,
    set_warehouse_active,
    update_warehouse,
)


@pytest.fixture()
def db() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine, tables=[warehouse_models.Warehouse.__table__])
    testing_session = sessionmaker(bind=engine, expire_on_commit=False)
    with testing_session() as session:
        yield session
    Base.metadata.drop_all(bind=engine, tables=[warehouse_models.Warehouse.__table__])
    engine.dispose()


def warehouse_payload(code: str = "BLR-01") -> WarehouseCreate:
    return WarehouseCreate(
        code=code,
        name="Bengaluru Central",
        address_line="12 Industrial Layout",
        city="Bengaluru",
        state="Karnataka",
        postal_code="560001",
    )


def test_create_warehouse_normalizes_code(db: Session) -> None:
    warehouse = create_warehouse(db, warehouse_payload(" blr-01 "))
    assert warehouse.code == "BLR-01"
    assert len(list_warehouses(db)) == 1


def test_duplicate_warehouse_code_is_rejected(db: Session) -> None:
    create_warehouse(db, warehouse_payload())
    with pytest.raises(WarehouseConflictError):
        create_warehouse(db, warehouse_payload("blr-01"))


def test_update_and_deactivate_warehouse(db: Session) -> None:
    warehouse = create_warehouse(db, warehouse_payload())
    updated = update_warehouse(
        db, warehouse.id, WarehouseUpdate(name="Bengaluru Main")
    )
    assert updated.name == "Bengaluru Main"

    inactive = set_warehouse_active(db, warehouse.id, False)
    assert inactive.is_active is False
    assert list_warehouses(db) == []
    assert len(list_warehouses(db, include_inactive=True)) == 1
