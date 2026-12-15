from flask import jsonify
from . import health
from .. import db


@health.route("/health")
def comprobar_salud():
    # Intento hacer una consulta mínima a PostgreSQL para ver si responde
    try:
        db.session.execute(db.text("SELECT 1"))
        # Todo bien: API viva y base de datos respondiendo -> 200
        return jsonify({"status": "ok", "database": "ok"}), 200
    except Exception:
        # La API está viva pero no llega a la base de datos -> 503 (servicio no disponible)
        return jsonify({"status": "error", "database": "down"}), 503