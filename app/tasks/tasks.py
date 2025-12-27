import httpx
import logging
from app.db.database import AsyncSessionLocal
from app.models.models import Currency
from app.nats.nats_client import nats_client

# Логгер
logger = logging.getLogger(__name__)

async def fetch_currency_rates():
    """
    Фоновая задача:
    1. Делает запрос к API ЦБ РФ
    2. Сохраняет данные в БД
    3. Отправляет уведомления в NATS
    """
    url = 'https://www.cbr-xml-daily.ru/daily_json.js'
    logger.info("[TASK] Starting currency fetch...")

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(url)
            
            if resp.status_code != 200:
                logger.error(f"❌ [TASK] API Error: {resp.status_code}")
                return

            data = resp.json()
            valute_dict = data.get('Valute', {})

            async with AsyncSessionLocal() as session:
                for code in ['USD', 'EUR', 'CNY']:
                    if code in valute_dict:
                        rate = valute_dict[code]['Value']
                        
                        # Сохраняем в БД
                        new_item = Currency(code=code, rate=rate)
                        session.add(new_item)
                        await session.commit()

                        # Публикуем событие
                        message = {'code': code, 'rate': rate, 'action': 'auto_update'}
                        await nats_client.publish('items.updates', message)
                        
                        logger.info(f"✅ [TASK] Processed: {code} = {rate}")

    except Exception as e:
        logger.error(f"❌ [TASK] Critical error: {e}")