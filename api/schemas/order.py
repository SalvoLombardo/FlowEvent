from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, field_validator

from ..models.order import OrderStatus


# ---------------------------------------------------------------------------
# OrderItem
# ---------------------------------------------------------------------------

class OrderItemCreate(BaseModel):
    item_name: str
    item_quantity: int = 1
    unit_price: Decimal
    extra_info: str | None = None

    @field_validator("item_quantity")
    @classmethod
    def quantity_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("item_quantity deve essere positivo")
        return v


class OrderItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    item_name: str
    item_quantity: int
    unit_price: Decimal
    extra_info: str | None


# ---------------------------------------------------------------------------
# Order
# ---------------------------------------------------------------------------

class OrderCreate(BaseModel):
    order_name: str
    customer_id: str | None = None
    extra_info: dict[str, Any] | None = None
    items: list[OrderItemCreate] = []


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True, use_enum_values=True)

    id: str
    order_name: str
    order_status: OrderStatus
    total_amount: Decimal
    extra_info: dict[str, Any] | None
    customer_id: str | None
    created_at: datetime
    updated_at: datetime
    items: list[OrderItemRead]


class OrderStatusUpdate(BaseModel):
    order_status: OrderStatus
