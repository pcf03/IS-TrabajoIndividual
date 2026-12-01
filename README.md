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