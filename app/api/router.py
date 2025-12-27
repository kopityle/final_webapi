from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

# Импорты из твоей структуры
from app.db.database import get_db
from app.db.crud import CurrencyCRUD 
from app.schemas.schemas import CurrencyResponse, CurrencyCreate
from app.tasks.tasks import fetch_currency_rates
from app.nats.nats_client import nats_client
from app.schemas.schemas import CurrencyUpdate

# Создаем роутер
router = APIRouter(prefix="/items", tags=["Валюты"])

@router.get("", response_model=List[CurrencyResponse], summary="Получить список всех валют")
async def get_items(
    skip: int = Query(0, description="Сколько пропустить"),
    limit: int = Query(100, description="Сколько показать"),
    db: AsyncSession = Depends(get_db)
):
    """
    Получает список валют через CRUD-класс.
    """
    return await CurrencyCRUD.get_all(db, skip=skip, limit=limit)

@router.get("/{item_id}", response_model=CurrencyResponse, summary="Получить валюту по ID")
async def get_item(item_id: str, db: AsyncSession = Depends(get_db)):
    """
    Получает одну запись по ID.
    """
    item = await CurrencyCRUD.get_by_id(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Валюта не найдена")
    return item

@router.post("", response_model=CurrencyResponse, status_code=201, summary="Создать запись")
async def create_item(data: CurrencyCreate, db: AsyncSession = Depends(get_db)):
    """
    Создает запись в БД и отправляет уведомление в NATS.
    """
    # 1. Сохраняем в БД через CRUD
    new_item = await CurrencyCRUD.create(db, code=data.code, rate=data.rate)

    # 2. Публикуем событие (Бизнес-логика остается в роутере или сервисе)
    await nats_client.publish("items.updates", {
        "action": "created",
        "code": new_item.code,
        "rate": new_item.rate
    })
    return new_item
@router.patch("/{item_id}", response_model=CurrencyResponse, summary="Обновить курс")
async def update_item(item_id: str, data: CurrencyUpdate, db: AsyncSession = Depends(get_db)):
    """
    Обновляет значение курса валюты по её ID.
    Отправляет уведомление 'updated' в NATS.
    """
    updated_item = await CurrencyCRUD.update(db, item_id, data.rate)
    
    if not updated_item:
        raise HTTPException(status_code=404, detail="Валюта не найдена")

    # Уведомляем NATS об изменении
    await nats_client.publish("items.updates", {
        "action": "updated",
        "id": item_id,
        "code": updated_item.code,
        "new_rate": updated_item.rate
    })
    
    return updated_item

@router.delete("/{item_id}", summary="Удалить запись")
async def delete_item(item_id: str, db: AsyncSession = Depends(get_db)):
    """
    Удаляет валюту из базы данных.
    Отправляет уведомление 'deleted' в NATS.
    """
    success = await CurrencyCRUD.delete(db, item_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Валюта не найдена")

    # Уведомляем NATS об удалении
    await nats_client.publish("items.updates", {
        "action": "deleted",
        "id": item_id
    })
    
    return {"status": "deleted", "id": item_id}
@router.post("/run", status_code=202, summary="Принудительный запуск")
async def run_task(bt: BackgroundTasks):
    """
    Запускает фоновую задачу (tasks/tasks.py).
    """
    bt.add_task(fetch_currency_rates)
    return {"status": "Task started", "details": "Check logs/websocket for updates"}


    