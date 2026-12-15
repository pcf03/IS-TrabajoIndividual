#!/usr/bin/env python3
# Receptor de avisos: Alertmanager le manda un POST con las alertas y aquí se apuntan en el log
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


class Receptor(BaseHTTPRequestHandler):
    def do_POST(self):
        # Leo el cuerpo de la petición, que Alertmanager manda en formato JSON
        longitud = int(self.headers.get("Content-Length", 0))
        cuerpo = self.rfile.read(longitud)
        try:
            datos = json.loads(cuerpo)
        except ValueError:
            datos = {}
        # Apunto una línea por cada alerta recibida: estado, nombre, severidad y descripción
        for alerta in datos.get("alerts", []):
            etiquetas = alerta.get("labels", {})
            textos = alerta.get("annotations", {})
            print(
                f"AVISO RECIBIDO: estado={alerta.get('status')} "
                f"alerta={etiquetas.get('alertname')} "
                f"severidad={etiquetas.get('severity')} "
                f"descripcion={textos.get('description')}",
                flush=True,
            )
        # Contesto 200 para que Alertmanager sepa que el aviso se entregó
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        # Silencio el log por defecto de http.server, para que solo salgan mis avisos
        pass


if __name__ == "__main__":
    # Escucho solo en local, en el puerto 5001
    HTTPServer(("127.0.0.1", 5001), Receptor).serve_forever()
