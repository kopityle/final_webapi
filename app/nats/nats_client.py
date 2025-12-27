import nats
import json
import logging
from app.config import settings

logger = logging.getLogger("uvicorn")

class NATSClient:
    """
    Клиент для работы с брокером сообщений NATS.
    Управляет подключением, публикацией и подпиской.
    """
    def __init__(self):
        self.nc = None

    async def connect(self):
        """Установка соединения с брокером"""
        try:
            self.nc = await nats.connect(settings.NATS_URL)
            logger.info(f" [NATS] Connected to {settings.NATS_URL}")
        except Exception as e:
            logger.error(f" [NATS] Connection failed: {e}")

    async def close(self):
        """Закрытие соединения"""
        if self.nc:
            await self.nc.close()
            logger.info("Of [NATS] Disconnected")

    async def publish(self, subject: str, data: dict):
        """Отправка сообщения"""
        if self.nc:
            try:
                payload = json.dumps(data).encode()
                await self.nc.publish(subject, payload)
                logger.info(f" [NATS] Published to '{subject}': {data}")
            except Exception as e:
                logger.error(f" [NATS] Publish error: {e}")

    async def subscribe(self, subject: str, callback):
        """Подписка на канал"""
        if self.nc:
            await self.nc.subscribe(subject, cb=callback)
            logger.info(f"[NATS] Subscribed to '{subject}'")

# Создаем один экземпляр на все приложение
nats_client = NATSClient()