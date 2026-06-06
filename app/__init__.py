from flask import Flask
from flask_cors import CORS
from flasgger import Swagger
from app.config import Config
from app import db
from app.routes.inventario import bp as inventario_bp

SWAGGER_CONFIG = {
    "title": "Servicio de Inventario",
    "version": "1.0.0",
    "description": "API REST para la gestión de inventario del restaurante distribuido — Grupo 3.",
    "termsOfService": "",
    "contact": {"name": "Grupo 3"},
    "uiversion": 3,
    "specs_route": "/docs/",
}


def create_app() -> Flask:
    app = Flask(__name__)
    CORS(app)

    Swagger(app, config=SWAGGER_CONFIG, merge=True)

    db.init_pool()
    app.register_blueprint(inventario_bp)

    return app
