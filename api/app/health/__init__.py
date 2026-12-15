from flask import Blueprint

# Blueprint con las rutas de comprobación de salud
health = Blueprint("health", __name__)

# Importo las vistas al final para que se registren en el blueprint
from . import views