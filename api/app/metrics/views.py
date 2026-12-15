import time                                    # para medir cuánto tarda cada petición
from flask import Response, g, request         # g guarda datos solo mientras dura una petición
from prometheus_client import (
    Counter, Histogram, CollectorRegistry, multiprocess, generate_latest, CONTENT_TYPE_LATEST
)
from . import metrics
from .. import db

# Contador de peticiones recibidas (solo sube)
peticiones = Counter("servicedesk_http_requests_total", "Número total de peticiones HTTP recibidas")
# Contador de respuestas de error (código 400 o mayor)
errores = Counter("servicedesk_http_errors_total", "Número total de respuestas HTTP de error")
# Histograma con el tiempo que tarda cada petición
duracion = Histogram("servicedesk_http_request_duration_seconds", "Tiempo de respuesta de las peticiones HTTP en segundos")

# Rutas que no cuento, para que las visitas de Prometheus no falseen los datos
IGNORAR = ("/metrics", "/health")

# Se ejecuta ANTES de cada petición: apunto la hora de inicio
@metrics.before_app_request
def inicio():
    g.inicio = time.perf_counter()

# Se ejecuta DESPUÉS de cada petición, con la respuesta ya preparada
@metrics.after_app_request
def fin(respuesta):
    if request.path in IGNORAR:
        return respuesta
    peticiones.inc()                                        # una petición más
    if respuesta.status_code >= 400:
        errores.inc()                                       # un error más
    duracion.observe(time.perf_counter() - g.inicio)        # apunto cuánto tardó
    return respuesta

# Ruta que Prometheus visitará para leer las métricas
@metrics.route("/metrics")
def metricas():
    # Cada proceso de gunicorn guarda sus contadores en la carpeta PROMETHEUS_MULTIPROC_DIR
    # y aquí los junto todos en una sola respuesta
    registro = CollectorRegistry()
    multiprocess.MultiProcessCollector(registro)
    datos = generate_latest(registro)
    # Estado de la base de datos en el momento de la consulta: 1 si responde, 0 si no
    try:
        db.session.execute(db.text("SELECT 1"))
        bd = 1
    except Exception:
        bd = 0
    extra = ("# HELP servicedesk_database_up 1 si PostgreSQL responde, 0 si no\n"
             "# TYPE servicedesk_database_up gauge\n"
             "servicedesk_database_up %d\n" % bd)
    return Response(datos + extra.encode(), mimetype=CONTENT_TYPE_LATEST)