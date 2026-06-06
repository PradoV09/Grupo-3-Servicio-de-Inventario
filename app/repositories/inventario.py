from contextlib import contextmanager
from app.db import get_pool


@contextmanager
def _cursor(commit: bool = False):
    conn = get_pool().getconn()
    try:
        with conn.cursor() as cur:
            yield cur
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        get_pool().putconn(conn)


def fetch_all() -> dict[str, int]:
    with _cursor() as cur:
        cur.execute("SELECT producto, cantidad FROM inventario ORDER BY id")
        return {producto: cantidad for producto, cantidad in cur.fetchall()}


def fetch_one(producto: str) -> int | None:
    with _cursor() as cur:
        cur.execute(
            "SELECT cantidad FROM inventario WHERE producto = %s", (producto,)
        )
        row = cur.fetchone()
    return row[0] if row else None


def fetch_and_update(producto: str, delta: int) -> tuple[int | None, int | None]:
    with _cursor(commit=True) as cur:
        cur.execute(
            "SELECT cantidad FROM inventario WHERE producto = %s FOR UPDATE",
            (producto,),
        )
        row = cur.fetchone()
        if row is None:
            return None, None

        nueva = row[0] + delta
        if nueva >= 0:
            cur.execute(
                "UPDATE inventario SET cantidad = %s WHERE producto = %s",
                (nueva, producto),
            )
        return row[0], nueva
