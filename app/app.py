from flask import Flask
from flask_cors import CORS
from config import Config
import db
import routes


def create_app() -> Flask:
    app = Flask(__name__)
    CORS(app)

    db.init_pool()
    app.register_blueprint(routes.bp)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=Config.PORT, debug=Config.DEBUG)
