#!/bin/bash
# Comprobación rápida de que ServiceDesk está sano
# Devuelve 0 si todo está bien y 1 si alguna comprobación falla

# Contador de comprobaciones que fallan
FALLOS=0

# Muestra OK o FALLO según salga el comando que se le pasa
comprobar() {
  # Primer argumento: nombre de la comprobación; el resto: el comando a ejecutar
  local nombre="$1"; shift
  if "$@" > /dev/null 2>&1; then
    printf "%-48s OK\n" "$nombre"
  else
    printf "%-48s FALLO\n" "$nombre"
    FALLOS=$((FALLOS + 1))
  fi
}

# 1. Servicios de systemd activos
for s in nginx servicedesk-api postgresql prometheus prometheus-node-exporter prometheus-alertmanager servicedesk-alert-receiver grafana-server; do
  comprobar "Servicio $s activo" systemctl is-active --quiet "$s"
done

# 2. La API responde y llega a la base de datos (200 en /health)
comprobar "Health de la API (base de datos incluida)" curl -sf http://127.0.0.1:8000/health

# 3. Nginx sirve la web y reenvía la API
comprobar "Web por Nginx (HTTPS)" curl -skf -o /dev/null https://127.0.0.1/
comprobar "API por Nginx" curl -skf -o /dev/null https://127.0.0.1/api/incidents

# 4. Prometheus: ningún objetivo caído (la consulta "up == 0" tiene que salir vacía)
CAIDOS=$(promtool query instant http://127.0.0.1:9090 'up == 0' 2>&1)
if [ -z "$CAIDOS" ]; then
  printf "%-48s OK\n" "Prometheus: todos los objetivos vivos"
else
  printf "%-48s FALLO\n" "Prometheus: todos los objetivos vivos"
  FALLOS=$((FALLOS + 1))
fi

# 5. Alertmanager responde y no hay alertas activas
if SALIDA=$(amtool --alertmanager.url=http://127.0.0.1:9093 alert 2>&1); then
  # Cuento las líneas de alertas (quito la cabecera)
  ACTIVAS=$(echo "$SALIDA" | tail -n +2 | wc -l)
  if [ "$ACTIVAS" -eq 0 ]; then
    printf "%-48s OK\n" "Alertmanager: sin alertas activas"
  else
    printf "%-48s FALLO\n" "Alertmanager: $ACTIVAS alertas activas"
    FALLOS=$((FALLOS + 1))
  fi
else
  printf "%-48s FALLO\n" "Alertmanager responde"
  FALLOS=$((FALLOS + 1))
fi

# 6. El disco raíz está por debajo del umbral de alerta (85 %)
USO=$(df --output=pcent / | tail -n 1 | tr -dc '0-9')
if [ "$USO" -lt 85 ]; then
  printf "%-48s OK\n" "Disco raíz por debajo del 85 % (${USO} %)"
else
  printf "%-48s FALLO\n" "Disco raíz al ${USO} %"
  FALLOS=$((FALLOS + 1))
fi

# Resultado final
if [ "$FALLOS" -eq 0 ]; then
  echo "TODO CORRECTO"
  exit 0
else
  echo "HAY $FALLOS COMPROBACIONES FALLIDAS"
  exit 1
fi
