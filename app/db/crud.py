from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List, Optional
from app.models.models import Currency

class CurrencyCRUD:
    """
    Класс для выполнения операций с базой данных.
    Инкапсулирует SQL-запросы.
    """

    @staticmethod
    async def get_all(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Currency]:
        """Получить список валют"""
        query = select(Currency).offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def get_by_id(db: AsyncSession, item_id: str) -> Optional[Currency]:
        """Получить одну валюту по ID"""
        query = select(Currency).where(Currency.id == item_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()
        
    @staticmethod
    async def create(db: AsyncSession, code: str, rate: float) -> Currency:
        """Создать новую запись в БД"""
        new_item = Currency(code=code, rate=rate)
        db.add(new_item)
        await db.commit()
        await db.refresh(new_item)
        return new_item
    
    @staticmethod
    async def update(db: AsyncSession, item_id: str, rate: float) -> Optional[Currency]:
        """Обновить курс валюты"""
        item = await CurrencyCRUD.get_by_id(db, item_id)
        if item:
            item.rate = rate
            await db.commit()
            await db.refresh(item)
            return item
        return None

    @staticmethod
    async def delete(db: AsyncSession, item_id: str) -> bool:
        """Удалить запись. Возвращает True, если удалено, False, если не найдено."""
        item = await CurrencyCRUD.get_by_id(db, item_id)
        if item:
            await db.delete(item)
            await db.commit()
            return True
        return False