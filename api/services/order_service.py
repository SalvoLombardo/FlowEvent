from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.order import Order, OrderItem, OrderStatus
from ..schemas.order import OrderCreate


async def create_order(session: AsyncSession, data: OrderCreate) -> Order:
    total = sum(
        (i.unit_price * i.item_quantity for i in data.items),
        Decimal("0"),
    )
    order = Order(
        order_name=data.order_name,
        customer_id=data.customer_id,
        extra_info=data.extra_info,
        total_amount=total,
        items=[
            OrderItem(
                item_name=i.item_name,
                item_quantity=i.item_quantity,
                unit_price=i.unit_price,
                extra_info=i.extra_info,
            )
            for i in data.items
        ],
    )
    session.add(order)
    await session.commit()
    await session.refresh(order)
    return order


async def get_order(session: AsyncSession, order_id: str) -> Order | None:
    result = await session.execute(
        select(Order).where(Order.id == order_id)
    )
    return result.scalar_one_or_none()


async def list_orders(
    session: AsyncSession,
    order_status: OrderStatus | None = None,
    offset: int = 0,
    limit: int = 20,
) -> list[Order]:
    q = (
        select(Order)
        .order_by(Order.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    if order_status is not None:
        q = q.where(Order.order_status == order_status)
    result = await session.execute(q)
    return list(result.scalars().all())


async def update_order_status(
    session: AsyncSession,
    order_id: str,
    new_status: OrderStatus,
) -> Order | None:
    order = await get_order(session, order_id)
    if order is None:
        return None
    order.order_status = new_status
    await session.commit()
    await session.refresh(order)
    return order


async def delete_order(session: AsyncSession, order_id: str) -> bool:
    order = await get_order(session, order_id)
    if order is None:
        return False
    await session.delete(order)
    await session.commit()
    return True
