from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config

db = SQLAlchemy()                       # objeto que gestiona la conexión con la base de datos

def create_app():
    app = Flask(__name__)               # crea la aplicación Flask
    app.config.from_object(Config)      # carga la configuración (la conexión a la BD)
    db.init_app(app)                    # enlaza la base de datos con la app

    from .api import api as api_blueprint
    app.register_blueprint(api_blueprint, url_prefix="/api")   # todas las rutas empezarán por /api

    return app