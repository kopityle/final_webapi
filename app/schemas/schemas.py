from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class CurrencyResponse(BaseModel):
    id: str
    code: str
    rate: float
    updated_at: datetime
    class Config: from_attributes = True

class CurrencyCreate(BaseModel):
    code: str
    rate: float

class CurrencyUpdate(BaseModel):
    rate: float

class CurrencyDelete(BaseModel):
    id: str
    
class WebSocketMessage(BaseModel):
    event_type: str
    data: Optional[dict] = None
