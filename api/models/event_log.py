import enum
from datetime import datetime, timezone

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from .base import Base, generate_uuid


class EventStatus(enum.Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"


def _now() -> datetime:
    return datetime.now(timezone.utc)


class EventLog(Base):
    """Registro di ogni evento che transita nel sistema.

    Serve sia come audit trail che come fonte per il retry dei worker.
    Il campo `payload` contiene il body raw dell'evento (webhook JSON,
    messaggio da Redis Stream, ecc.).
    """

    __tablename__ = "event_logs"

    id = sa.Column(UUID(as_uuid=False), primary_key=True, default=generate_uuid)

    # Tipo di evento, es. "order.created", "file.uploaded", "webhook.received"
    event_type = sa.Column(sa.String(100), nullable=False, index=True)

    # Origine dell'evento, es. "webhook", "api", "upload", "redis_stream"
    event_source = sa.Column(sa.String(50), nullable=False)

    # Body completo dell'evento
    payload = sa.Column(JSONB, nullable=False, default=dict)

    status = sa.Column(
        sa.Enum(EventStatus),
        nullable=False,
        default=EventStatus.pending,
        index=True,
    )

    # FK opzionale verso l'ordine collegato (può essere None per eventi generici)
    order_id = sa.Column(
        UUID(as_uuid=False),
        sa.ForeignKey("orders.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=_now)
    processed_at = sa.Column(sa.DateTime(timezone=True), nullable=True)

    # Quante volte il worker ha già tentato di processare questo evento
    retry_count = sa.Column(sa.Integer, nullable=False, default=0)

    # Messaggio di errore dell'ultimo tentativo fallito
    error_message = sa.Column(sa.Text, nullable=True)

    order = relationship("Order", back_populates="event_logs")
