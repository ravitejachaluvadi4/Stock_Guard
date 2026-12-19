from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

class PurchaseOrderItemCreate(BaseModel):
    product_id: int = Field(gt=0)
    ordered_quantity: Decimal = Field(gt=0, allow_inf_nan=False, max_digits=14, decimal_places=3)
    unit_cost: Decimal = Field(ge=0, allow_inf_nan=False, max_digits=14, decimal_places=2)

class PurchaseOrderCreate(BaseModel):
    order_number: str = Field(min_length=3, max_length=40)
    supplier_id: int = Field(gt=0)
    warehouse_id: int = Field(gt=0)
    expected_date: date | None = None
    notes: str | None = None
    items: list[PurchaseOrderItemCreate] = Field(min_length=1)
    @model_validator(mode="after")
    def validate_unique_products(self):
        ids = [item.product_id for item in self.items]
        if len(ids) != len(set(ids)): raise ValueError("A product can appear only once in a purchase order.")
        return self

class ReceivePurchaseOrderItem(BaseModel):
    item_id: int = Field(gt=0)
    quantity: Decimal = Field(gt=0, allow_inf_nan=False, max_digits=14, decimal_places=3)

class ReceivePurchaseOrderRequest(BaseModel):
    items: list[ReceivePurchaseOrderItem] = Field(min_length=1)
    @model_validator(mode="after")
    def validate_unique_items(self):
        ids = [item.item_id for item in self.items]
        if len(ids) != len(set(ids)): raise ValueError("A purchase-order item can appear only once per receipt.")
        return self

class PurchaseOrderItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    model_config = ConfigDict(from_attributes=True)
    id: int
    product_id: int
    ordered_quantity: Decimal
    received_quantity: Decimal
    unit_cost: Decimal

class PurchaseOrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    model_config = ConfigDict(from_attributes=True)
    id: int
    order_number: str
    supplier_id: int
    warehouse_id: int
    status: Literal["draft", "submitted", "partially_received", "received", "cancelled"]
    expected_date: date | None
    notes: str | None
    created_by: int
    created_at: datetime
    updated_at: datetime
    items: list[PurchaseOrderItemResponse]
