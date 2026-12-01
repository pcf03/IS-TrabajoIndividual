#!/bin/bash
# Genera un certificado autofirmado válido 1 año y lo guarda donde lo espera Nginx
sudo openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
  -keyout /etc/ssl/private/servicedesk.key \
  -out /etc/ssl/certs/servicedesk.crt \
  -subj "/C=ES/O=ServiceDesk/CN=servicedesk" \
  -addext "subjectAltName=IP:156.35.165.18,DNS:servicedesk"
# La clave privada solo la puede leer root
sudo chmod 600 /etc/ssl/private/servicedesk.key