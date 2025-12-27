import os

class Settings:
    PROJECT_NAME: str = "Currency Monitor API"
    VERSION: str = "1.0.0"
    
    # БД
    DATABASE_URL: str = "sqlite+aiosqlite:///./finance.db"
    
    # NATS
    NATS_URL: str = os.getenv("NATS_URL", "nats://localhost:4222")
    NATS_SUBJECT: str = "currency.updates"
    
    # URL ЦБ РФ
    CBR_API_URL: str = "https://www.cbr-xml-daily.ru/daily_json.js"

settings = Settings()