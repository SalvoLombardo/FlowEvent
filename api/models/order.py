import enum
from datetime import datetime, timezone

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship, validates

from .base import Base, generate_uuid


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------

class OrderStatus(enum.Enum):
    pending = "pending"
    processing = "processing"
    shipped = "shipped"
    delivered = "delivered"
    cancelled = "cancelled"
    failed = "failed"


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _now() -> datetime:
    return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

class Customer(Base):
    __tablename__ = "customers"

    id = sa.Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    name = sa.Column(sa.String(150), nullable=False)
    email = sa.Column(sa.String(255), unique=True, nullable=False, index=True)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=_now)

    orders: list["Order"] = relationship(
        "Order", back_populates="customer", lazy="selectin"
    )


class Order(Base):
    __tablename__ = "orders"

    id = sa.Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    
    order_name = sa.Column(sa.String(100), nullable=False)
    order_status = sa.Column(
        sa.Enum(OrderStatus), nullable=False, default=OrderStatus.pending, index=True
    )
    total_amount = sa.Column(sa.Numeric(10, 2), nullable=False, default=0)
    # Campi extra strutturati come JSON invece di una stringa libera
    extra_info = sa.Column(JSONB, nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=_now)
    updated_at = sa.Column(
        sa.DateTime(timezone=True), nullable=False, default=_now, onupdate=_now
    )


    #FK-------
    customer_id = sa.Column(
        UUID(as_uuid=False),
        sa.ForeignKey("customers.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    customer: "Customer" = relationship("Customer", back_populates="orders")
    items: list["OrderItem"] = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    event_logs: list["EventLog"] = relationship(  # type: ignore[name-defined]
        "EventLog", back_populates="order", lazy="selectin"
    )


class OrderItem(Base):
    __tablename__ = "order_items"

    id = sa.Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    
    item_name = sa.Column(sa.String(100), nullable=False)
    item_quantity = sa.Column(sa.Integer, nullable=False, default=1)
    unit_price = sa.Column(sa.Numeric(10, 2), nullable=False, default=0)
    extra_info = sa.Column(sa.String(255), nullable=True)

    #FK-----
    order_id = sa.Column(
        UUID(as_uuid=False),
        sa.ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    order: "Order" = relationship("Order", back_populates="items")

    @validates("item_quantity")
    def validate_quantity(self, key: str, value: int) -> int:
        if value <= 0:
            raise ValueError(f"{key} deve essere positivo, ricevuto: {value}")
        return value


class DailyStats(Base):
    """Snapshot giornaliero aggregato — popolato dal worker, non dall'API."""

    __tablename__ = "daily_stats"

    id = sa.Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)
    stat_date = sa.Column(sa.Date, unique=True, nullable=False, index=True)
    total_orders = sa.Column(sa.Integer, nullable=False, default=0)
    total_revenue = sa.Column(sa.Numeric(12, 2), nullable=False, default=0)
    events_processed = sa.Column(sa.Integer, nullable=False, default=0)
    events_failed = sa.Column(sa.Integer, nullable=False, default=0)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=_now)
