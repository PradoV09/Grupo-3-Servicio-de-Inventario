class ProductoNoEncontrado(Exception):
    def __init__(self, producto: str):
        self.producto = producto
        super().__init__(f"Producto '{producto}' no encontrado")


class StockInsuficiente(Exception):
    def __init__(self, producto: str, disponible: int, solicitado: int):
        self.producto = producto
        self.disponible = disponible
        self.solicitado = solicitado
        super().__init__(
            f"Stock insuficiente para '{producto}': disponible {disponible}, solicitado {abs(solicitado)}"
        )
