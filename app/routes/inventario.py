from flask import Blueprint, jsonify, request
from app.services import inventario as service
from app.exceptions import ProductoNoEncontrado, StockInsuficiente

bp = Blueprint("inventario", __name__, url_prefix="/inventario")


@bp.get("")
def listar():
    """
    Obtener todo el inventario
    ---
    tags:
      - Inventario
    summary: Retorna todos los productos con sus cantidades disponibles
    responses:
      200:
        description: Inventario completo
        schema:
          type: object
          example:
            Hamburguesa: 30
            Papas: 50
            Gaseosa: 40
            Pizza: 25
            Agua: 60
    """
    return jsonify(service.listar_inventario()), 200


@bp.get("/<producto>")
def consultar(producto: str):
    """
    Consultar un producto específico
    ---
    tags:
      - Inventario
    summary: Retorna la cantidad disponible de un producto por nombre
    parameters:
      - name: producto
        in: path
        type: string
        required: true
        description: Nombre exacto del producto
        example: Hamburguesa
    responses:
      200:
        description: Producto encontrado
        schema:
          type: object
          properties:
            producto:
              type: string
              example: Hamburguesa
            cantidad:
              type: integer
              example: 30
      404:
        description: Producto no encontrado
        schema:
          type: object
          properties:
            error:
              type: string
              example: "Producto 'Sushi' no encontrado"
    """
    cantidad = service.consultar_producto(producto)
    return jsonify({"producto": producto, "cantidad": cantidad}), 200


@bp.post("/actualizar")
def actualizar():
    """
    Actualizar stock de un producto
    ---
    tags:
      - Inventario
    summary: Descuenta o repone stock de un producto
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - producto
            - cantidad
          properties:
            producto:
              type: string
              description: Nombre del producto a actualizar
              example: Hamburguesa
            cantidad:
              type: integer
              description: Cantidad a descontar (negativo) o reponer (positivo)
              example: -2
    responses:
      200:
        description: Stock actualizado correctamente
        schema:
          type: object
          properties:
            producto:
              type: string
              example: Hamburguesa
            cantidad_disponible:
              type: integer
              example: 28
      400:
        description: Stock insuficiente o campos inválidos
        schema:
          type: object
          properties:
            error:
              type: string
              example: "Stock insuficiente para 'Pizza': disponible 25, solicitado 100"
      404:
        description: Producto no encontrado
        schema:
          type: object
          properties:
            error:
              type: string
              example: "Producto 'Sushi' no encontrado"
    """
    body = request.get_json(silent=True) or {}
    producto = body.get("producto")
    cantidad = body.get("cantidad")

    if not producto or cantidad is None:
        return jsonify({"error": "Se requieren los campos 'producto' y 'cantidad'"}), 400

    if not isinstance(cantidad, int):
        return jsonify({"error": "'cantidad' debe ser un entero"}), 400

    nueva = service.actualizar_stock(producto, cantidad)
    return jsonify({"producto": producto, "cantidad_disponible": nueva}), 200


@bp.errorhandler(ProductoNoEncontrado)
def handle_not_found(e: ProductoNoEncontrado):
    return jsonify({"error": str(e)}), 404


@bp.errorhandler(StockInsuficiente)
def handle_stock(e: StockInsuficiente):
    return jsonify({"error": str(e)}), 400
