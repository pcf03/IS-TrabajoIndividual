#!/bin/bash
# Dirección de la API que voy a cargar y dirección de Prometheus
URL="http://127.0.0.1:8000/api/incidents"
PROM="http://127.0.0.1:9090"

# Función: le pregunta algo a Prometheus y devuelve solo el número de la respuesta
valor() {
  promtool query instant "$PROM" "$1" | sed 's/.*=> \([^ ]*\) @.*/\1/'
}

# Cabecera de la tabla de resultados
echo "concurrencia | req/s (ab) | p95 ab (ms) | fallos | req/s max (Prom) | CPU max % | RAM max % | p95 API (s)"
# Niveles de concurrencia: 1, 5, 20, 50 y 100 peticiones simultáneas
for C in 1 5 20 50 100; do
  # Lanzo ab durante 60 segundos y guardo su salida para sacar los datos
  SALIDA=$(ab -n 1000000 -t 60 -c $C $URL 2>/dev/null)
  RPS=$(echo "$SALIDA" | awk '/Requests per second/{print $4}')
  P95=$(echo "$SALIDA" | awk '$1=="95%"{print $2}')
  ERR=$(echo "$SALIDA" | awk '/Failed requests/{print $3}')
  # Espero 20 segundos para que Prometheus lea los últimos datos
  sleep 20
  # Máximos que midió Prometheus en los últimos 75 segundos (la prueba y un poco más)
  RPSP=$(valor 'max_over_time(sum(rate(servicedesk_http_requests_total[30s]))[75s:15s])')
  CPU=$(valor 'max_over_time((100 - avg(rate(node_cpu_seconds_total{mode="idle"}[30s])) * 100)[75s:15s])')
  RAM=$(valor 'max_over_time((100 * (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes))[75s:15s])')
  LAT=$(valor 'max_over_time(histogram_quantile(0.95, sum by (le) (rate(servicedesk_http_request_duration_seconds_bucket[30s])))[75s:15s])')
  # Una línea por nivel con todos los datos
  echo "$C | $RPS | $P95 | $ERR | $RPSP | $CPU | $RAM | $LAT"
  # Pausa de 30 segundos para separar los niveles en Grafana
  sleep 30
done
# Hora de fin de la prueba
echo "Fin: $(date +%H:%M:%S)"
