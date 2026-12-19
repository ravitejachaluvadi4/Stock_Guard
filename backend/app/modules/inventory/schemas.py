from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.modules.inventory.models import MovementType


class InventoryAdjustmentCreate(BaseModel):
    product_id: int = Field(gt=0)
    warehouse_id: int = Field(gt=0)
    quantity_delta: Decimal = Field(
        description="Positive to add stock; negative to remove stock.",
        allow_inf_nan=False,
        max_digits=14,
        decimal_places=3,
    )
    note: str = Field(min_length=3, max_length=255)


class InventoryQuantityAction(BaseModel):
    product_id: int = Field(gt=0)
    warehouse_id: int = Field(gt=0)
    quantity: Decimal = Field(gt=0, allow_inf_nan=False, max_digits=14, decimal_places=3)
    note: str = Field(min_length=3, max_length=255)


class InventoryResponse(BaseModel):
    id: int
    product_id: int
    warehouse_id: int
    on_hand: Decimal
    reserved: Decimal
    available: Decimal
    updated_at: datetime


class InventoryListResponse(BaseModel):
    items: list[InventoryResponse]
    total: int
    limit: int
    offset: int


class StockMovementResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    inventory_id: int
    movement_type: MovementType
    quantity: Decimal
    reference_type: str | None
    reference_id: int | None
    note: str | None
    performed_by: int
    created_at: datetime
