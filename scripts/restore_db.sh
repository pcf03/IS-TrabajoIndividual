#!/bin/bash
# Restaura la base de datos servicedesk desde una copia (se ejecuta como usuario postgres)
# OJO: borra la base de datos actual y la sustituye por la copia
# Uso: restore_db.sh [fichero.dump]   (sin argumento usa la copia más reciente)
set -euo pipefail

# Carpeta de copias y copia elegida: la que se pasa como argumento o la última
DESTINO="/var/backups/servicedesk"
COPIA="${1:-$(ls -t "$DESTINO"/*.dump | head -n 1)}"

# Antes de tocar nada compruebo que la copia no está alterada (si tiene checksum)
if [ -f "$COPIA.sha256" ]; then sha256sum -c "$COPIA.sha256"; fi

echo "Restaurando desde: $COPIA"
echo "Inicio: $(date +%T)"
# Borro la base de datos (cerrando las conexiones) y la creo vacía con su propietario
dropdb --force --if-exists servicedesk
createdb -O servicedesk_app servicedesk
# Cargo la copia en la base de datos nueva
pg_restore -d servicedesk "$COPIA"
echo "Fin: $(date +%T)"
# Compruebo que hay datos otra vez
psql servicedesk -c "SELECT count(*) AS incidencias FROM incidents;"
