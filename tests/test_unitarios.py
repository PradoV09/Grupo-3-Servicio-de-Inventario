"""
Tests unitarios del servicio de inventario.
La base de datos se mockea completamente — no se requiere conexión real.
"""
import pytest
from unittest.mock import patch, MagicMock

from app.services import inventario as service
from app.exceptions import ProductoNoEncontrado, StockInsuficiente

REPO = "app.services.inventario.repo"


# ---------------------------------------------------------------------------
# listar_inventario
# ---------------------------------------------------------------------------

class TestListarInventario:
    def test_retorna_dict_con_todos_los_productos(self):
        esperado = {"Hamburguesa": 30, "Papas": 50, "Gaseosa": 40}

        with patch(f"{REPO}.fetch_all", return_value=esperado):
            resultado = service.listar_inventario()

        assert resultado == esperado

    def test_retorna_dict_vacio_cuando_no_hay_productos(self):
        with patch(f"{REPO}.fetch_all", return_value={}):
            resultado = service.listar_inventario()

        assert resultado == {}


# ---------------------------------------------------------------------------
# consultar_producto
# ---------------------------------------------------------------------------

class TestConsultarProducto:
    def test_retorna_cantidad_cuando_el_producto_existe(self):
        with patch(f"{REPO}.fetch_one", return_value=30):
            cantidad = service.consultar_producto("Hamburguesa")

        assert cantidad == 30

    def test_lanza_excepcion_si_producto_no_existe(self):
        with patch(f"{REPO}.fetch_one", return_value=None):
            with pytest.raises(ProductoNoEncontrado) as exc_info:
                service.consultar_producto("Inexistente")

        assert "Inexistente" in str(exc_info.value)


# ---------------------------------------------------------------------------
# actualizar_stock
# ---------------------------------------------------------------------------

class TestActualizarStock:
    def test_descuenta_stock_correctamente(self):
        # Stock actual: 30, delta: -2 → nueva cantidad: 28
        with patch(f"{REPO}.fetch_and_update", return_value=(30, 28)):
            nueva = service.actualizar_stock("Hamburguesa", -2)

        assert nueva == 28

    def test_suma_stock_correctamente(self):
        with patch(f"{REPO}.fetch_and_update", return_value=(30, 40)):
            nueva = service.actualizar_stock("Hamburguesa", 10)

        assert nueva == 40

    def test_lanza_excepcion_si_producto_no_existe(self):
        with patch(f"{REPO}.fetch_and_update", return_value=(None, None)):
            with pytest.raises(ProductoNoEncontrado) as exc_info:
                service.actualizar_stock("Inexistente", -1)

        assert "Inexistente" in str(exc_info.value)

    def test_lanza_excepcion_si_stock_queda_negativo(self):
        # Stock actual: 5, se intentan descontar 10 → nueva: -5
        with patch(f"{REPO}.fetch_and_update", return_value=(5, -5)):
            with pytest.raises(StockInsuficiente) as exc_info:
                service.actualizar_stock("Papas", -10)

        error = exc_info.value
        assert error.producto == "Papas"
        assert error.disponible == 5

    def test_lanza_excepcion_con_mensaje_descriptivo(self):
        with patch(f"{REPO}.fetch_and_update", return_value=(5, -5)):
            with pytest.raises(StockInsuficiente) as exc_info:
                service.actualizar_stock("Papas", -10)

        assert "disponible 5" in str(exc_info.value)
        assert "solicitado 10" in str(exc_info.value)

    def test_permite_dejar_stock_en_cero(self):
        with patch(f"{REPO}.fetch_and_update", return_value=(5, 0)):
            nueva = service.actualizar_stock("Agua", -5)

        assert nueva == 0


# ---------------------------------------------------------------------------
# Excepciones de dominio
# ---------------------------------------------------------------------------

class TestExcepciones:
    def test_producto_no_encontrado_hereda_de_exception(self):
        exc = ProductoNoEncontrado("Sushi")
        assert isinstance(exc, Exception)
        assert exc.producto == "Sushi"

    def test_stock_insuficiente_guarda_atributos(self):
        exc = StockInsuficiente("Pizza", disponible=2, solicitado=-10)
        assert exc.producto == "Pizza"
        assert exc.disponible == 2
        assert exc.solicitado == -10
