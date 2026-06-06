import os
import pytest
import psycopg2
from dotenv import load_dotenv

load_dotenv()

TEST_DB = "inventario_test_db"
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 5432)),
    "user": os.getenv("DB_USER", "admin"),
    "password": os.getenv("DB_PASSWORD", "admin123"),
}

PRODUCTOS_INICIALES = [
    ("Hamburguesa", 30),
    ("Papas", 50),
    ("Gaseosa", 40),
    ("Pizza", 25),
    ("Agua", 60),
]


def _connect(dbname: str = TEST_DB):
    return psycopg2.connect(dbname=dbname, **DB_CONFIG)


@pytest.fixture(scope="session", autouse=True)
def crear_base_de_datos():
    """Crea inventario_test_db una vez por sesión y la elimina al terminar."""
    conn = psycopg2.connect(dbname="postgres", **DB_CONFIG)
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute(f"DROP DATABASE IF EXISTS {TEST_DB}")
        cur.execute(f"CREATE DATABASE {TEST_DB}")
    conn.close()

    conn = _connect()
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS inventario (
                id SERIAL PRIMARY KEY,
                producto VARCHAR(100) UNIQUE NOT NULL,
                cantidad INT NOT NULL DEFAULT 0
            )
            """
        )
    conn.close()

    yield

    conn = psycopg2.connect(dbname="postgres", **DB_CONFIG)
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute(
            f"""
            SELECT pg_terminate_backend(pid)
            FROM pg_stat_activity
            WHERE datname = '{TEST_DB}' AND pid <> pg_backend_pid()
            """
        )
        cur.execute(f"DROP DATABASE IF EXISTS {TEST_DB}")
    conn.close()


@pytest.fixture
def db_conn():
    """Conexión limpia a la BD de prueba para cada test."""
    conn = _connect()
    yield conn
    conn.close()


@pytest.fixture
def datos_limpios(db_conn):
    """Inserta los productos de ejemplo antes de cada test y limpia después."""
    with db_conn.cursor() as cur:
        cur.execute("TRUNCATE TABLE inventario RESTART IDENTITY")
        cur.executemany(
            "INSERT INTO inventario (producto, cantidad) VALUES (%s, %s)",
            PRODUCTOS_INICIALES,
        )
    db_conn.commit()

    yield

    with db_conn.cursor() as cur:
        cur.execute("TRUNCATE TABLE inventario RESTART IDENTITY")
    db_conn.commit()


@pytest.fixture
def flask_app(monkeypatch):
    """
    App de Flask apuntando a la BD de prueba.
    Parchea DB_NAME antes de que create_app() inicialice el pool.
    """
    monkeypatch.setenv("DB_NAME", TEST_DB)

    # Reinicia el pool para que tome el nuevo DB_NAME
    import app.db as db_module
    import importlib
    import app.config as cfg_module

    importlib.reload(cfg_module)
    importlib.reload(db_module)

    from app import create_app
    flask_application = create_app()
    flask_application.config["TESTING"] = True

    return flask_application


@pytest.fixture
def client(flask_app, datos_limpios):
    """Test client de Flask con datos iniciales cargados."""
    with flask_app.test_client() as c:
        yield c
