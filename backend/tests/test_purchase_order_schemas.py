from datetime import date, datetime, timezone
from decimal import Decimal
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.modules.purchase_orders.schemas import (
    PurchaseOrderCreate,
    PurchaseOrderResponse,
    ReceivePurchaseOrderRequest,
)


def test_purchase_order_rejects_duplicate_product_lines() -> None:
    with pytest.raises(ValidationError):
        PurchaseOrderCreate(
            order_number="PO-2026-001",
            supplier_id=1,
            warehouse_id=1,
            items=[
                {"product_id": 4, "ordered_quantity": "5", "unit_cost": "10.00"},
                {"product_id": 4, "ordered_quantity": "2", "unit_cost": "10.00"},
            ],
        )


def test_receipt_rejects_duplicate_order_item_lines() -> None:
    with pytest.raises(ValidationError):
        ReceivePurchaseOrderRequest(
            items=[
                {"item_id": 12, "quantity": "2"},
                {"item_id": 12, "quantity": "1"},
            ]
        )


def test_purchase_order_rejects_zero_quantity() -> None:
    with pytest.raises(ValidationError):
        PurchaseOrderCreate(
            order_number="PO-2026-002",
            supplier_id=1,
            warehouse_id=1,
            items=[{"product_id": 2, "ordered_quantity": "0", "unit_cost": "1.00"}],
        )


def test_purchase_order_response_serializes_orm_attributes() -> None:
    item = SimpleNamespace(
        id=8, product_id=3, ordered_quantity=Decimal("4.000"),
        received_quantity=Decimal("1.000"), unit_cost=Decimal("2.50"),
    )
    now = datetime.now(timezone.utc)
    order = SimpleNamespace(
        id=5, order_number="PO-2026-005", supplier_id=2, warehouse_id=1,
        status="partially_received", expected_date=date(2026, 12, 22),
        notes=None, created_by=7, created_at=now, updated_at=now, items=[item],
    )
    response = PurchaseOrderResponse.model_validate(order)
    assert response.items[0].received_quantity == Decimal("1.000")
