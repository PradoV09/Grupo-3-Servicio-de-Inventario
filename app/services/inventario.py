from app.repositories import inventario as repo
from app.exceptions import ProductoNoEncontrado, StockInsuficiente


def listar_inventario() -> dict[str, int]:
    return repo.fetch_all()


def consultar_producto(producto: str) -> int:
    cantidad = repo.fetch_one(producto)
    if cantidad is None:
        raise ProductoNoEncontrado(producto)
    return cantidad


def actualizar_stock(producto: str, delta: int) -> int:
    actual, nueva = repo.fetch_and_update(producto, delta)
    if actual is None:
        raise ProductoNoEncontrado(producto)
    if nueva < 0:
        raise StockInsuficiente(producto, actual, delta)
    return nueva
