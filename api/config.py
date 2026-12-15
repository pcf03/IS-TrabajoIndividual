import os
from dotenv import load_dotenv   # librería que lee el fichero .env

load_dotenv()                    # carga las variables del .env en el entorno

class Config:
    # Dirección de la base de datos: sale del .env, no está escrita en el código
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URI")
    # Desactiva un aviso innecesario de SQLAlchemy
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Antes de usar una conexión del pool comprueba que sigue viva; si PostgreSQL se reinició, abre otra
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}