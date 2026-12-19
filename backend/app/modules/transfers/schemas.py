from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class TransferItemCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: Decimal = Field(gt=0, max_digits=14, decimal_places=3)


class TransferCreate(BaseModel):
    transfer_number: str = Field(min_length=3, max_length=40)
    source_warehouse_id: int = Field(gt=0)
    destination_warehouse_id: int = Field(gt=0)
    notes: str | None = Field(default=None, max_length=255)
    items: list[TransferItemCreate] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_transfer(self):
        if self.source_warehouse_id == self.destination_warehouse_id:
            raise ValueError("Source and destination warehouses must be different.")
        ids = [item.product_id for item in self.items]
        if len(ids) != len(set(ids)):
            raise ValueError("A product can appear only once in a transfer.")
        return self


class TransferItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: Decimal


class TransferResponse(BaseModel):
    id: int
    transfer_number: str
    source_warehouse_id: int
    destination_warehouse_id: int
    status: Literal["requested", "approved", "dispatched", "received", "cancelled"]
    notes: str | None
    requested_by: int
    approved_by: int | None
    created_at: datetime
    updated_at: datetime
    items: list[TransferItemResponse]
