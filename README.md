# ServiceDesk – cómo encender y manejar todo

## Qué hay y dónde
- Web (HTML/CSS/JS): /var/www/servicedesk, servida por Nginx
- Nginx: puertos 80 (redirige) y 443 (HTTPS), config en /etc/nginx/sites-available/servicedesk
- API (Flask + gunicorn): 127.0.0.1:8000, servicio `servicedesk-api`, código en /opt/servicedesk/api
- Base de datos: PostgreSQL en 127.0.0.1:5432
- Variables de entorno: /etc/servicedesk/servicedesk.env

## Si acabo de encender la máquina
No hay que hacer nada: Nginx, PostgreSQL y la API arrancan solos.
Para comprobarlo:

    systemctl is-active nginx postgresql servicedesk-api
    curl -k -I https://127.0.0.1/api/incidents    # debe dar 200

La web está en https://156.35.165.18/ (el navegador avisa del certificado autofirmado).

## Manejar la API
    sudo systemctl start servicedesk-api
    sudo systemctl stop servicedesk-api
    sudo systemctl restart servicedesk-api
    systemctl status servicedesk-api

## Si cambio algo
- Código de la API:
    sudo rsync -a --exclude venv --exclude __pycache__ --exclude .env ~/IS-TrabajoIndividual/api/ /opt/servicedesk/api/
    sudo chown -R servicedesk:servicedesk /opt/servicedesk/api
    sudo systemctl restart servicedesk-api
- Web:
    sudo cp -r ~/IS-TrabajoIndividual/web/* /var/www/servicedesk/   (y Ctrl+F5 en el navegador)
- Config de Nginx:
    sudo cp ~/IS-TrabajoIndividual/configs/nginx/servicedesk.conf /etc/nginx/sites-available/servicedesk
    sudo nginx -t && sudo systemctl reload nginx
- Fichero del servicio:
    sudo cp ~/IS-TrabajoIndividual/configs/systemd/servicedesk-api.service /etc/systemd/system/
    sudo systemctl daemon-reload && sudo systemctl restart servicedesk-api

## Ver qué pasa (logs)
    sudo journalctl -u servicedesk-api -n 30 --no-pager
    sudo tail -n 20 /var/log/nginx/access.log
    sudo tail -n 20 /var/log/nginx/error.log
## Accesos

| Servicio | Enlace | Cómo entrar |
|---|---|---|
| Aplicación web (Nginx, HTTPS autofirmado) | https://156.35.165.18 | Desde el navegador; aceptar el aviso del certificado |
| API (a través de Nginx) | https://156.35.165.18/api/incidents | No requiere autenticación |
| Health check | http://127.0.0.1:8000/health | Solo desde la propia máquina (`curl`) |
| Métricas de la aplicación | http://127.0.0.1:8000/metrics | Solo desde la propia máquina; las lee Prometheus |
| Prometheus (alertas) | http://127.0.0.1:9090/classic/alerts | Reenvío del puerto 9090 en VS Code |
| Prometheus (consultas) | http://127.0.0.1:9090/classic/graph | Reenvío del puerto 9090 en VS Code |
| Grafana | http://127.0.0.1:3000 | Reenvío del puerto 3000 en VS Code; usuario admin |
| Alertmanager | http://127.0.0.1:9093 | No tiene web; se consulta con `amtool --alertmanager.url=http://127.0.0.1:9093 alert` |

## Cómo arrancar el entorno

Todos los servicios están habilitados con systemd, así que arrancan solos con la máquina. Solo hay que conectarse y comprobar que todo está bien.

1. Conectarse a la máquina virtual por SSH (por ejemplo con VS Code Remote SSH): `ssh uo287992@156.35.165.18`. Fuera de la red de la universidad hace falta la VPN.
2. Comprobar que todo funciona con el script de comprobación:

   ```bash
   servicedesk-comprobar
   ```

   Si sale `TODO CORRECTO`, el servicio y la monitorización están en marcha.

3. Si algún servicio está parado, arrancarlo a mano (el que falle de esta lista):

   ```bash
   sudo systemctl start postgresql servicedesk-api nginx
   sudo systemctl start prometheus prometheus-node-exporter prometheus-alertmanager
   sudo systemctl start servicedesk-alert-receiver grafana-server
   ```

4. Reenviar los puertos de Grafana y Prometheus a tu ordenador. Escuchan solo en `127.0.0.1` de la máquina, así que se abren con el reenvío de puertos de VS Code (pestaña *Ports*, botón *Add Port*) para el 3000 y el 9090.
5. Abrir en el navegador:

   | Qué | Dirección |
   |---|---|
   | Web de ServiceDesk | https://156.35.165.18 (el certificado es autofirmado, hay que aceptar el aviso) |
   | Grafana | http://localhost:3000 |
   | Prometheus (alertas) | http://localhost:9090/classic/alerts |

6. Comprobar que la web lista las incidencias, que en el dashboard de Grafana la API y la base de datos están en azul y que las siete alertas están en `inactive`.