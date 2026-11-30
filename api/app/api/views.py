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
    """Lista todas las incidencias
    ---
    tags:
      - Incidencias
    parameters:
      - name: status
        in: query
        type: string
        required: false
        enum: [abierta, en curso, cerrada]
        description: Devuelve solo las incidencias con ese estado
    responses:
      200:
        description: Lista de incidencias (puede estar vacía)
        schema:
          type: array
          items:
            $ref: '#/definitions/Incident'
    """
    consulta = Incident.query.order_by(Incident.id)
    estado = request.args.get("status")            # filtro opcional: /api/incidents?status=abierta
    if estado:
        consulta = consulta.filter_by(status=estado)
    return jsonify([i.to_dict() for i in consulta.all()])


@api.route("/incidents/<int:id>", methods=["GET"])
def ver_incidencia(id):
    """Consulta una incidencia
    ---
    tags:
      - Incidencias
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: Identificador de la incidencia
    responses:
      200:
        description: La incidencia pedida
        schema:
          $ref: '#/definitions/Incident'
      404:
        description: La incidencia no existe
        schema:
          $ref: '#/definitions/Error'
    """
    incidencia = db.get_or_404(Incident, id)       # si no existe, devuelve 404 solo
    return jsonify(incidencia.to_dict())


@api.route("/incidents", methods=["POST"])
def crear_incidencia():
    """Crea una incidencia
    ---
    tags:
      - Incidencias
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required: [title]
          properties:
            title: {type: string, example: "No funciona el correo"}
            description: {type: string, example: "Da error al enviar"}
            priority: {type: string, enum: [baja, media, alta], example: alta}
    responses:
      201:
        description: Incidencia creada
        schema:
          $ref: '#/definitions/Incident'
      400:
        description: Falta el JSON, falta el título o la prioridad no es válida
        schema:
          $ref: '#/definitions/Error'
    """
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
    """Modifica una incidencia
    ---
    tags:
      - Incidencias
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: Identificador de la incidencia
      - name: body
        in: body
        required: true
        description: Solo hace falta enviar los campos que se quieren cambiar
        schema:
          type: object
          properties:
            title: {type: string}
            description: {type: string}
            priority: {type: string, enum: [baja, media, alta]}
            status: {type: string, enum: [abierta, en curso, cerrada]}
    responses:
      200:
        description: Incidencia modificada
        schema:
          $ref: '#/definitions/Incident'
      400:
        description: JSON ausente o con valores no válidos
        schema:
          $ref: '#/definitions/Error'
      404:
        description: La incidencia no existe
        schema:
          $ref: '#/definitions/Error'
    """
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
    """Borra una incidencia y sus comentarios
    ---
    tags:
      - Incidencias
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: Identificador de la incidencia
    responses:
      204:
        description: Incidencia borrada (no devuelve contenido)
      404:
        description: La incidencia no existe
        schema:
          $ref: '#/definitions/Error'
    """
    incidencia = db.get_or_404(Incident, id)
    db.session.delete(incidencia)                  # los comentarios se borran por el CASCADE
    db.session.commit()
    return "", 204                                 # 204 = hecho, sin contenido que devolver


# ---------- COMENTARIOS ----------

@api.route("/incidents/<int:id>/comments", methods=["GET"])
def listar_comentarios(id):
    """Lista los comentarios de una incidencia
    ---
    tags:
      - Comentarios
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: Identificador de la incidencia
    responses:
      200:
        description: Lista de comentarios
        schema:
          type: array
          items:
            $ref: '#/definitions/Comment'
      404:
        description: La incidencia no existe
        schema:
          $ref: '#/definitions/Error'
    """
    db.get_or_404(Incident, id)                    # comprueba que la incidencia existe
    comentarios = Comment.query.filter_by(incident_id=id).order_by(Comment.id).all()
    return jsonify([c.to_dict() for c in comentarios])


@api.route("/incidents/<int:id>/comments", methods=["POST"])
def anadir_comentario(id):
    """Añade un comentario a una incidencia
    ---
    tags:
      - Comentarios
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: Identificador de la incidencia
      - name: body
        in: body
        required: true
        schema:
          type: object
          required: [user_id, comment]
          properties:
            user_id: {type: integer, example: 1}
            comment: {type: string, example: "Lo estoy mirando"}
    responses:
      201:
        description: Comentario creado
        schema:
          $ref: '#/definitions/Comment'
      400:
        description: Faltan campos obligatorios
        schema:
          $ref: '#/definitions/Error'
      404:
        description: La incidencia o el usuario no existen
        schema:
          $ref: '#/definitions/Error'
    """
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
    """Lista los usuarios
    ---
    tags:
      - Usuarios
    responses:
      200:
        description: Lista de usuarios
        schema:
          type: array
          items:
            $ref: '#/definitions/User'
    """
    return jsonify([u.to_dict() for u in User.query.order_by(User.id).all()])


@api.route("/users", methods=["POST"])
def crear_usuario():
    """Crea un usuario
    ---
    tags:
      - Usuarios
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required: [name, email]
          properties:
            name: {type: string, example: "Ana"}
            email: {type: string, example: "ana@ejemplo.com"}
    responses:
      201:
        description: Usuario creado
        schema:
          $ref: '#/definitions/User'
      400:
        description: Faltan campos obligatorios
        schema:
          $ref: '#/definitions/Error'
      409:
        description: Ya existe un usuario con ese email
        schema:
          $ref: '#/definitions/Error'
    """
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