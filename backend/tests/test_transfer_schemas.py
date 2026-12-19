import pytest
from pydantic import ValidationError

from app.modules.transfers.schemas import TransferCreate


def test_transfer_rejects_same_warehouse() -> None:
    with pytest.raises(ValidationError):
        TransferCreate(
            transfer_number="TR-001", source_warehouse_id=1, destination_warehouse_id=1,
            items=[{"product_id": 1, "quantity": "3"}],
        )


def test_transfer_rejects_duplicate_product_lines() -> None:
    with pytest.raises(ValidationError):
        TransferCreate(
            transfer_number="TR-002", source_warehouse_id=1, destination_warehouse_id=2,
            items=[{"product_id": 1, "quantity": "3"}, {"product_id": 1, "quantity": "2"}],
        )
