from app import db

class User(db.Model):
    __tablename__ = "users"                         # nombre de la tabla que ya creaste en PostgreSQL
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), nullable=False, unique=True)

    def to_dict(self):                              # convierte el objeto a diccionario para devolverlo como JSON
        return {"id": self.id, "name": self.name, "email": self.email}


class Incident(db.Model):
    __tablename__ = "incidents"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    priority = db.Column(db.String(20), nullable=False, server_default="media")   # valor por defecto de la BD
    status = db.Column(db.String(20), nullable=False, server_default="abierta")
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())
    # onupdate: cada vez que se modifica la incidencia, la fecha se actualiza sola
    updated_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now(), onupdate=db.func.now())

    # Relación con los comentarios; passive_deletes deja que la BD haga el ON DELETE CASCADE
    comments = db.relationship("Comment", backref="incident", cascade="all, delete-orphan", passive_deletes=True)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "status": self.status,
            "created_at": self.created_at.isoformat(),     # las fechas se pasan a texto
            "updated_at": self.updated_at.isoformat(),
        }


class Comment(db.Model):
    __tablename__ = "comments"
    id = db.Column(db.Integer, primary_key=True)
    incident_id = db.Column(db.Integer, db.ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    comment = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    def to_dict(self):
        return {
            "id": self.id,
            "incident_id": self.incident_id,
            "user_id": self.user_id,
            "comment": self.comment,
            "created_at": self.created_at.isoformat(),
        }