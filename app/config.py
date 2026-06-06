import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", 5432))
    DB_NAME = os.getenv("DB_NAME", "inventario_db")
    DB_USER = os.getenv("DB_USER", "admin")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "admin123")

    POOL_MIN_CONN = int(os.getenv("POOL_MIN_CONN", 1))
    POOL_MAX_CONN = int(os.getenv("POOL_MAX_CONN", 10))

    PORT = int(os.getenv("PORT", 5003))
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"
