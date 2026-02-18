from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi import status as http_status
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_session
from ..models.order import OrderStatus
from ..schemas.order import OrderCreate, OrderRead, OrderStatusUpdate
from ..services import order_service

router = APIRouter(prefix="/orders", tags=["orders"])

# Alias per non ripetere Depends(get_session) ovunque
Session = Annotated[AsyncSession, Depends(get_session)]


@router.post("/", response_model=OrderRead, status_code=http_status.HTTP_201_CREATED)
async def create_order(data: OrderCreate, session: Session) -> OrderRead:
    return await order_service.create_order(session, data)


@router.get("/", response_model=list[OrderRead])
async def list_orders(
    session: Session,
    order_status: OrderStatus | None = Query(None, description="Filtra per stato"),
    offset: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
) -> list[OrderRead]:
    return await order_service.list_orders(session, order_status, offset, limit)


@router.get("/{order_id}", response_model=OrderRead)
async def get_order(order_id: str, session: Session) -> OrderRead:
    order = await order_service.get_order(session, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Ordine non trovato")
    return order


@router.patch("/{order_id}/status", response_model=OrderRead)
async def update_order_status(
    order_id: str,
    body: OrderStatusUpdate,
    session: Session,
) -> OrderRead:
    order = await order_service.update_order_status(
        session, order_id, body.order_status
    )
    if order is None:
        raise HTTPException(status_code=404, detail="Ordine non trovato")
    return order


@router.delete("/{order_id}", status_code=http_status.HTTP_204_NO_CONTENT)
async def delete_order(order_id: str, session: Session) -> None:
    deleted = await order_service.delete_order(session, order_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Ordine non trovato")
