from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flasgger import Swagger          # librería que genera la documentación Swagger
from config import Config

db = SQLAlchemy()

# La documentación se sirve bajo /api para que más adelante Nginx la deje pasar
swagger_config = {
    "headers": [],
    "specs": [{
        "endpoint": "apispec",
        "route": "/api/apispec.json",              # la documentación en formato JSON
        "rule_filter": lambda rule: True,          # documenta todas las rutas
        "model_filter": lambda tag: True,
    }],
    "static_url_path": "/api/flasgger_static",     # ficheros de la página (css, js)
    "swagger_ui": True,
    "specs_route": "/api/docs/",                   # la página de Swagger estará aquí
}

# Datos generales y estructuras que se reutilizan en todos los endpoints
swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "ServiceDesk API",
        "description": "API REST para gestionar incidencias y sus comentarios.",
        "version": "1.0",
    },
    "definitions": {
        "Incident": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "example": 1},
                "title": {"type": "string", "example": "No funciona el correo"},
                "description": {"type": "string", "example": "Da error al enviar"},
                "priority": {"type": "string", "enum": ["baja", "media", "alta"], "example": "alta"},
                "status": {"type": "string", "enum": ["abierta", "en curso", "cerrada"], "example": "abierta"},
                "created_at": {"type": "string", "example": "2026-11-28T10:20:50.038109"},
                "updated_at": {"type": "string", "example": "2026-11-28T10:20:50.038109"},
            },
        },
        "Comment": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "example": 1},
                "incident_id": {"type": "integer", "example": 1},
                "user_id": {"type": "integer", "example": 1},
                "comment": {"type": "string", "example": "Lo estoy mirando"},
                "created_at": {"type": "string", "example": "2026-11-28T10:21:21.369071"},
            },
        },
        "User": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "example": 1},
                "name": {"type": "string", "example": "Ana"},
                "email": {"type": "string", "example": "ana@ejemplo.com"},
            },
        },
        "Error": {
            "type": "object",
            "properties": {"error": {"type": "string", "example": "Descripción del error"}},
        },
    },
}

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    Swagger(app, config=swagger_config, template=swagger_template)   # activa Swagger en la app

    from .api import api as api_blueprint
    app.register_blueprint(api_blueprint, url_prefix="/api")

    # Registro el blueprint de métricas (/metrics) en la raíz, fuera de /api/ para que Nginx no lo exponga
    from .metrics import metrics as metrics_blueprint
    app.register_blueprint(metrics_blueprint)

    # Registro el blueprint de health check (/health), también en la raíz
    from .health import health as health_blueprint
    app.register_blueprint(health_blueprint)

    return app