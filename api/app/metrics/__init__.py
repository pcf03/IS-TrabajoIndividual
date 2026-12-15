from flask import Blueprint

metrics = Blueprint("metrics", __name__)   # grupo de rutas de las métricas
from . import views                        # carga las rutas (al final para evitar importaciones circulares)