from flask import Blueprint

api = Blueprint("api", __name__)        # un blueprint agrupa las rutas de la API

from . import views                     # carga las rutas (al final para evitar importaciones circulares)