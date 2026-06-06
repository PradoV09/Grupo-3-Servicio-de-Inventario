from psycopg2 import pool
from app.config import Config

_pool: pool.ThreadedConnectionPool | None = None


def init_pool() -> None:
    global _pool
    _pool = pool.ThreadedConnectionPool(
        Config.POOL_MIN_CONN,
        Config.POOL_MAX_CONN,
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        dbname=Config.DB_NAME,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
    )


def get_pool() -> pool.ThreadedConnectionPool:
    if _pool is None:
        raise RuntimeError("Pool de conexiones no inicializado")
    return _pool
