import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import List
from datetime import datetime
from app.schemas.schemas import WebSocketMessage # Предполагаем, что ты добавил схему

# Настраиваем логгер
logger = logging.getLogger("uvicorn")

# 1. Менеджер подключений (Логика)
class ConnectionManager:
    """
    Класс для управления списком активных WebSocket-клиентов.
    """
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active_connections.append(ws)
        logger.info(f"[WS] Client connected. Total: {len(self.active_connections)}")

    def disconnect(self, ws: WebSocket):
        if ws in self.active_connections:
            self.active_connections.remove(ws)
            logger.info(f"[WS] Client disconnected")

    async def broadcast(self, message: str):
        """Отправка сообщения всем подключенным клиентам"""
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                self.disconnect(connection)

# Создаем глобальный экземпляр менеджера
manager = ConnectionManager()

# 2. Роутер (Маршрут)
router = APIRouter()

@router.websocket("/ws/items")
async def websocket_endpoint(ws: WebSocket):
    """
    Эндпоинт для WebSocket соединения.
    """
    await manager.connect(ws)
    try:
        # Отправляем приветствие при подключении
        welcome = WebSocketMessage(
            event_type="connection_established",
            data={"message": "Welcome to Currency Monitor"}
        )
        await ws.send_text(welcome.model_dump_json())

        # Слушаем канал, чтобы держать соединение открытым
        while True:
            await ws.receive_text()
            
    except WebSocketDisconnect:
        manager.disconnect(ws)
    except Exception as e:
        logger.error(f"WS Error: {e}")
        manager.disconnect(ws)