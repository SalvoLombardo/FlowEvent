from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI

from .database import engine
from .models.base import Base
from .routes import orders


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # Crea le tabelle se non esistono.
    # In produzione usa Alembic per le migrazioni.
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(
    title="Event-Driven App",
    description="Sistema event-driven con message queue: FastAPI + Redis Streams + PostgreSQL",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(orders.router)
