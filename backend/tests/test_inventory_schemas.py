from datetime import datetime, timezone
from decimal import Decimal
from types import SimpleNamespace
from app.modules.inventory.schemas import StockMovementResponse

def test_stock_movement_response_serializes_orm_attributes() -> None:
    row = SimpleNamespace(
        id=1, inventory_id=7, movement_type="receipt", quantity=Decimal("3.000"),
        reference_type="purchase_order", reference_id=12, note="received",
        performed_by=2, created_at=datetime.now(timezone.utc),
    )
    response = StockMovementResponse.model_validate(row)
    assert response.movement_type.value == "receipt"
    assert response.quantity == Decimal("3.000")
