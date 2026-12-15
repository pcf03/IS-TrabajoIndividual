#!/bin/bash
# Copia de seguridad de la base de datos servicedesk (se ejecuta como usuario postgres)
# Si cualquier comando falla, el script se para y systemd marca el servicio como fallido
set -euo pipefail

# Carpeta donde se guardan las copias y días que se conservan
DESTINO="/var/backups/servicedesk"
DIAS=7

# Nombre del fichero con fecha y hora, para que cada copia sea distinta
FICHERO="$DESTINO/servicedesk_$(date +%Y-%m-%d_%H-%M-%S).dump"

# Copia con pg_dump en formato "custom" (-Fc): comprimido y restaurable con pg_restore
pg_dump -Fc servicedesk -f "$FICHERO"

# Verificación 1: el fichero existe y no está vacío
test -s "$FICHERO"

# Verificación 2: pg_restore lee el contenido de la copia sin restaurarla; si está corrupta, falla
pg_restore --list "$FICHERO" > /dev/null

# Guardo el checksum para poder comprobar más adelante que el fichero no ha cambiado
sha256sum "$FICHERO" > "$FICHERO.sha256"

# Borro las copias (y sus checksums) de más de 7 días
find "$DESTINO" -name 'servicedesk_*' -mtime +"$DIAS" -delete

# Mensaje final, que queda en el diario de systemd
echo "Copia correcta: $FICHERO ($(du -h "$FICHERO" | cut -f1))"
