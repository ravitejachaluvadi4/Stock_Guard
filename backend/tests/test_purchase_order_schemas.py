import pytest
from pydantic import ValidationError

from app.modules.purchase_orders.schemas import (
    PurchaseOrderCreate,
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
