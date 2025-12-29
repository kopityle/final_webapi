import json
from fastapi import FastAPI
from contextlib import asynccontextmanager
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.db.database import engine, Base
from app.api.router import router as api_router
from app.ws.websocket import router as ws_router, manager # Импортируем роутер И менеджер
from app.nats.nats_client import nats_client
from app.tasks.tasks import fetch_currency_rates
from app.schemas.schemas import WebSocketMessage

# Функция-связка: NATS -> WebSocket
async def nats_to_ws_handler(msg):
    data = json.loads(msg.data.decode())
    ws_msg = WebSocketMessage(event_type="update", data=data)
    # Рассылаем
    await manager.broadcast(ws_msg.model_dump_json())

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. БД
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # 2. NATS
    await nats_client.connect()
    await nats_client.subscribe("items.updates", nats_to_ws_handler)
    
    # 3. Планировщик задач
    scheduler = AsyncIOScheduler()
    scheduler.add_job(fetch_currency_rates, 'interval', minutes=1)
    scheduler.start()
    
    yield
    
    # Очистка
    await nats_client.close()

app = FastAPI(title="Final Project API", lifespan=lifespan)

# Подключаем роутеры
app.include_router(api_router)
app.include_router(ws_router)