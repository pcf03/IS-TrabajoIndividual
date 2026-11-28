from app import create_app

app = create_app()                      # gunicorn buscará esta variable "app"

if __name__ == "__main__":
    # Solo para pruebas a mano: escucha en 127.0.0.1, o sea, solo desde dentro de la máquina
    app.run(host="127.0.0.1", port=8000)