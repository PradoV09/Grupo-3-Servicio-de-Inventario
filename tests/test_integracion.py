"""
Tests de integración del Servicio de Inventario.
Requieren PostgreSQL corriendo con inventario_test_db disponible.
Ejecutar: pytest tests/test_integracion.py
"""
import pytest

pytestmark = pytest.mark.usefixtures("datos_limpios")


# ---------------------------------------------------------------------------
# GET /inventario
# ---------------------------------------------------------------------------

class TestGetInventario:
    def test_retorna_200(self, client):
        resp = client.get("/inventario")
        assert resp.status_code == 200

    def test_retorna_json_con_todos_los_productos(self, client):
        resp = client.get("/inventario")
        data = resp.get_json()

        assert "Hamburguesa" in data
        assert "Papas" in data
        assert "Gaseosa" in data
        assert "Pizza" in data
        assert "Agua" in data

    def test_cantidades_iniciales_son_correctas(self, client):
        resp = client.get("/inventario")
        data = resp.get_json()

        assert data["Hamburguesa"] == 30
        assert data["Papas"] == 50
        assert data["Gaseosa"] == 40
        assert data["Pizza"] == 25
        assert data["Agua"] == 60


# ---------------------------------------------------------------------------
# GET /inventario/<producto>
# ---------------------------------------------------------------------------

class TestGetProducto:
    def test_retorna_200_y_cantidad_correcta(self, client):
        resp = client.get("/inventario/Hamburguesa")
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["producto"] == "Hamburguesa"
        assert data["cantidad"] == 30

    def test_retorna_404_si_producto_no_existe(self, client):
        resp = client.get("/inventario/Sushi")
        assert resp.status_code == 404

    def test_respuesta_404_contiene_mensaje_de_error(self, client):
        resp = client.get("/inventario/Sushi")
        data = resp.get_json()
        assert "error" in data
        assert "Sushi" in data["error"]


# ---------------------------------------------------------------------------
# POST /inventario/actualizar
# ---------------------------------------------------------------------------

class TestPostActualizar:
    def test_descuenta_stock_y_retorna_200(self, client):
        resp = client.post(
            "/inventario/actualizar",
            json={"producto": "Hamburguesa", "cantidad": -2},
        )
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["producto"] == "Hamburguesa"
        assert data["cantidad_disponible"] == 28

    def test_descuento_se_persiste_en_bd(self, client):
        client.post(
            "/inventario/actualizar",
            json={"producto": "Papas", "cantidad": -10},
        )
        resp = client.get("/inventario/Papas")
        assert resp.get_json()["cantidad"] == 40

    def test_retorna_404_si_producto_no_existe(self, client):
        resp = client.post(
            "/inventario/actualizar",
            json={"producto": "Sushi", "cantidad": -1},
        )
        assert resp.status_code == 404

    def test_retorna_400_si_stock_insuficiente(self, client):
        resp = client.post(
            "/inventario/actualizar",
            json={"producto": "Pizza", "cantidad": -100},
        )
        assert resp.status_code == 400

    def test_mensaje_de_error_cuando_stock_insuficiente(self, client):
        resp = client.post(
            "/inventario/actualizar",
            json={"producto": "Pizza", "cantidad": -100},
        )
        data = resp.get_json()
        assert "error" in data
        assert "Pizza" in data["error"]

    def test_retorna_400_si_faltan_campos(self, client):
        resp = client.post("/inventario/actualizar", json={"producto": "Agua"})
        assert resp.status_code == 400

    def test_retorna_400_si_cantidad_no_es_entero(self, client):
        resp = client.post(
            "/inventario/actualizar",
            json={"producto": "Agua", "cantidad": "mucho"},
        )
        assert resp.status_code == 400

    def test_retorna_400_si_body_vacio(self, client):
        resp = client.post("/inventario/actualizar", json={})
        assert resp.status_code == 400

    def test_permite_sumar_stock(self, client):
        resp = client.post(
            "/inventario/actualizar",
            json={"producto": "Agua", "cantidad": 10},
        )
        assert resp.status_code == 200
        assert resp.get_json()["cantidad_disponible"] == 70

    def test_permite_dejar_stock_en_cero(self, client):
        resp = client.post(
            "/inventario/actualizar",
            json={"producto": "Pizza", "cantidad": -25},
        )
        assert resp.status_code == 200
        assert resp.get_json()["cantidad_disponible"] == 0
