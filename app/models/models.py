from sqlalchemy import Column, String, Float, DateTime
from app.db.database import Base
from datetime import datetime
import uuid

class Currency(Base):
    """
    SQLAlchemy модель для таблицы курсов валют.
    Хранит историю изменений или текущие значения.
    """
    __tablename__ = 'currencies'

    id = Column(
        String, 
        primary_key=True, 
        default=lambda: str(uuid.uuid4()), 
        index=True
    )
    code = Column(String, index=True, nullable=False, comment="Код валюты (ISO)")
    rate = Column(Float, nullable=False, comment="Значение курса")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Currency(code='{self.code}', rate={self.rate})>"