# Event-Driven App

Sistema event-driven con message queue per la gestione di ordini e notifiche in tempo reale.

## Architettura

```
                        ┌─────────────────────────────────────────────┐
                        │                  FastAPI                     │
   Clients / Webhooks ──►  POST /orders   POST /events   WS /ws/{id}  │
                        └────────┬────────────┬──────────────┬─────────┘
                                 │            │              │
                                 ▼            ▼              │ notify
                          PostgreSQL     Redis Stream        │
                          (ORM models)   (message queue)     │
                                              │              │
                                    ┌─────────▼──────────┐  │
                                    │   Async Workers     ├──┘
                                    │  (consumer group)   │
                                    └─────────────────────┘
```

**Flusso base:**
1. Il client chiama l'API (o arriva un webhook)
2. FastAPI salva l'entità su PostgreSQL e pubblica un evento su Redis Stream
3. Il worker consuma l'evento, aggiorna lo stato, e invia una notifica via WebSocket

## Stack

| Layer | Tecnologia |
|---|---|
| API | FastAPI (async) |
| ORM | SQLAlchemy 2.0 (async) |
| Database | PostgreSQL |
| Message Queue | Redis Streams |
| Real-time | WebSocket (FastAPI native) |
| Monitoring | Prometheus + Grafana |
| Runtime | Python 3.14, venv |

## Struttura del progetto

```
event-driven-app/
├── api/
│   ├── main.py                  # Entry point FastAPI, lifespan
│   ├── config.py                # Impostazioni (pydantic-settings)
│   ├── database.py              # Engine async, sessione, get_session
│   ├── models/
│   │   ├── base.py              # DeclarativeBase condivisa
│   │   ├── order.py             # Order, OrderItem, Customer, DailyStats
│   │   └── event_log.py         # EventLog
│   ├── schemas/
│   │   └── order.py             # Pydantic schemas (request/response)
│   ├── routes/
│   │   ├── orders.py            # CRUD ordini
│   │   └── ws.py                # WebSocket endpoint
│   └── services/
│       ├── order_service.py     # Business logic ordini
│       └── event_publisher.py   # Pubblicazione eventi su Redis
├── shared/
│   ├── redis_client.py          # Client Redis condiviso tra API e worker
│   └── event_schemas.py         # Schema eventi Redis (Pydantic)
├── monitoring/
│   ├── prometheus.yml
│   └── grafana/
├── docker-compose.yaml
└── .env
```

## Modelli ORM

### `Order`
Ordine principale. Stato gestito tramite enum: `pending → processing → shipped → delivered` (oppure `cancelled` / `failed`).
Collegato a `Customer` (FK nullable con `SET NULL`) e a `OrderItem` (cascade delete).

### `OrderItem`
Singola riga d'ordine. Validazione lato ORM su `item_quantity > 0` via `@validates`.

### `Customer`
Anagrafica cliente. Relazione 1-N con `Order`.

### `EventLog`
Audit trail di ogni evento che transita nel sistema. Tiene traccia di `retry_count` e `error_message` per il retry dei worker. Payload raw salvato come JSONB.

### `DailyStats`
Snapshot giornaliero aggregato (ordini, revenue, eventi). Popolato esclusivamente dai worker, non dall'API.

## Setup

> Da completare man mano che vengono aggiunti i componenti.

```bash
# Dipendenze
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Variabili d'ambiente
cp .env.example .env  # poi edita DATABASE_URL, REDIS_URL

# Avvio servizi (PostgreSQL + Redis)
docker compose up -d

# Avvio API
fastapi dev api/main.py
```

## Stato sviluppo

- [x] Database engine (async SQLAlchemy)
- [x] Modelli ORM (Order, OrderItem, Customer, EventLog, DailyStats)
- [x] Pydantic schemas (OrderCreate, OrderRead, OrderStatusUpdate, OrderItemCreate/Read)
- [x] Service layer (create, get, list, update status, delete)
- [x] Routes CRUD ordini (POST / GET / GET {id} / PATCH {id}/status / DELETE {id})
- [x] FastAPI app con lifespan (create_all al boot)
- [ ] WebSocket endpoint
- [ ] Redis client + event publisher
- [ ] Worker asincrono (consumer group)
- [ ] Docker Compose completo
- [ ] Monitoring (Prometheus + Grafana)
