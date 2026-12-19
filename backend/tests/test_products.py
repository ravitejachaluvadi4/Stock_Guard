from collections.abc import Generator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.modules.products import models as product_models  # noqa: F401
from app.modules.products.schemas import CategoryCreate, ProductCreate, ProductUpdate
from app.modules.products.service import (
    ProductConflictError,
    create_category,
    create_product,
    deactivate_product,
    list_products,
    update_product,
)


@pytest.fixture()
def db() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(
        bind=engine,
        tables=[
            product_models.Category.__table__,
            product_models.Product.__table__,
        ],
    )
    testing_session = sessionmaker(bind=engine, expire_on_commit=False)
    with testing_session() as session:
        yield session
    Base.metadata.drop_all(
        bind=engine,
        tables=[
            product_models.Product.__table__,
            product_models.Category.__table__,
        ],
    )
    engine.dispose()


def test_create_product_normalizes_sku_and_lists_by_search(db: Session) -> None:
    product = create_product(
        db,
        ProductCreate(sku="  sku-100 ", name="Wireless Mouse"),
    )

    assert product.sku == "SKU-100"
    items, total = list_products(
        db, search="mouse", active_only=True, limit=20, offset=0
    )
    assert total == 1
    assert items[0].id == product.id


def test_duplicate_sku_is_rejected(db: Session) -> None:
    create_product(db, ProductCreate(sku="SKU-200", name="Keyboard"))

    with pytest.raises(ProductConflictError):
        create_product(db, ProductCreate(sku=" sku-200 ", name="Second Keyboard"))


def test_product_can_be_updated_and_deactivated(db: Session) -> None:
    product = create_product(
        db, ProductCreate(sku="SKU-300", name="USB Hub")
    )

    updated = update_product(
        db, product.id, ProductUpdate(name="USB-C Hub")
    )
    assert updated.name == "USB-C Hub"

    deactivated = deactivate_product(db, product.id)
    assert deactivated.is_active is False

    active_items, active_total = list_products(
        db, search=None, active_only=True, limit=20, offset=0
    )
    all_items, all_total = list_products(
        db, search=None, active_only=False, limit=20, offset=0
    )
    assert active_total == 0
    assert active_items == []
    assert all_total == 1
    assert all_items[0].is_active is False


def test_category_can_be_created_and_assigned(db: Session) -> None:
    category = create_category(
        db, CategoryCreate(name="Electronics", description="Electronic goods")
    )
    product = create_product(
        db,
        ProductCreate(sku="SKU-400", name="Monitor", category_id=category.id),
    )

    assert product.category_id == category.id
