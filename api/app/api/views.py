from flask import jsonify, request, abort
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException
from . import api
from .. import db
from ..models import User, Incident, Comment

PRIORIDADES = ("baja", "media", "alta")             # valores permitidos
ESTADOS = ("abierta", "en curso", "cerrada")


# Cualquier error de la API se devuelve en JSON (en vez de una página HTML)
@api.errorhandler(HTTPException)
def error_json(e):
    return jsonify({"error": e.description}), e.code


def leer_json():
    datos = request.get_json(silent=True)          # intenta leer el JSON que envía el cliente
    if not datos:
        abort(400, "Hay que enviar un JSON en el cuerpo de la petición")
    return datos


# ---------- INCIDENCIAS ----------

@api.route("/incidents", methods=["GET"])
def listar_incidencias():
    consulta = Incident.query.order_by(Incident.id)
    estado = request.args.get("status")            # filtro opcional: /api/incidents?status=abierta
    if estado:
        consulta = consulta.filter_by(status=estado)
    return jsonify([i.to_dict() for i in consulta.all()])        # 200 por defecto


@api.route("/incidents/<int:id>", methods=["GET"])
def ver_incidencia(id):
    incidencia = db.get_or_404(Incident, id)       # si no existe, devuelve 404 solo
    return jsonify(incidencia.to_dict())


@api.route("/incidents", methods=["POST"])
def crear_incidencia():
    datos = leer_json()
    if not datos.get("title"):
        abort(400, "El campo 'title' es obligatorio")
    prioridad = datos.get("priority", "media")
    if prioridad not in PRIORIDADES:
        abort(400, "priority debe ser: " + ", ".join(PRIORIDADES))

    incidencia = Incident(title=datos["title"], description=datos.get("description"), priority=prioridad)
    db.session.add(incidencia)                     # prepara el INSERT
    db.session.commit()                            # lo ejecuta de verdad
    return jsonify(incidencia.to_dict()), 201      # 201 = creado


@api.route("/incidents/<int:id>", methods=["PUT"])
def modificar_incidencia(id):
    incidencia = db.get_or_404(Incident, id)
    datos = leer_json()

    if "title" in datos:
        if not datos["title"]:
            abort(400, "El título no puede estar vacío")
        incidencia.title = datos["title"]
    if "description" in datos:
        incidencia.description = datos["description"]
    if "priority" in datos:
        if datos["priority"] not in PRIORIDADES:
            abort(400, "priority debe ser: " + ", ".join(PRIORIDADES))
        incidencia.priority = datos["priority"]
    if "status" in datos:
        if datos["status"] not in ESTADOS:
            abort(400, "status debe ser: " + ", ".join(ESTADOS))
        incidencia.status = datos["status"]

    db.session.commit()
    return jsonify(incidencia.to_dict())


@api.route("/incidents/<int:id>", methods=["DELETE"])
def borrar_incidencia(id):
    incidencia = db.get_or_404(Incident, id)
    db.session.delete(incidencia)                  # los comentarios se borran por el CASCADE
    db.session.commit()
    return "", 204                                 # 204 = hecho, sin contenido que devolver


# ---------- COMENTARIOS ----------

@api.route("/incidents/<int:id>/comments", methods=["GET"])
def listar_comentarios(id):
    db.get_or_404(Incident, id)                    # comprueba que la incidencia existe
    comentarios = Comment.query.filter_by(incident_id=id).order_by(Comment.id).all()
    return jsonify([c.to_dict() for c in comentarios])


@api.route("/incidents/<int:id>/comments", methods=["POST"])
def anadir_comentario(id):
    db.get_or_404(Incident, id)
    datos = leer_json()
    if not datos.get("comment") or not datos.get("user_id"):
        abort(400, "Los campos 'comment' y 'user_id' son obligatorios")
    db.get_or_404(User, datos["user_id"])          # el usuario también tiene que existir

    comentario = Comment(incident_id=id, user_id=datos["user_id"], comment=datos["comment"])
    db.session.add(comentario)
    db.session.commit()
    return jsonify(comentario.to_dict()), 201


# ---------- USUARIOS (hacen falta para poder comentar) ----------

@api.route("/users", methods=["GET"])
def listar_usuarios():
    return jsonify([u.to_dict() for u in User.query.order_by(User.id).all()])


@api.route("/users", methods=["POST"])
def crear_usuario():
    datos = leer_json()
    if not datos.get("name") or not datos.get("email"):
        abort(400, "Los campos 'name' y 'email' son obligatorios")
    usuario = User(name=datos["name"], email=datos["email"])
    db.session.add(usuario)
    try:
        db.session.commit()
    except IntegrityError:                         # el email ya existe (es único)
        db.session.rollback()
        abort(409, "Ya existe un usuario con ese email")   # 409 = conflicto
    return jsonify(usuario.to_dict()), 201