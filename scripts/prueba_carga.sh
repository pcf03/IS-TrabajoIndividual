#!/bin/bash
# Dirección que voy a cargar: la lista de incidencias (consulta a PostgreSQL)
URL="http://127.0.0.1:8000/api/incidents"
# Peticiones totales de cada nivel
N=3000
# Tres niveles: 5, 20 y 50 peticiones simultáneas
for C in 5 20 50; do
  echo "=== Concurrencia $C: $N peticiones ==="
  # Hora de inicio de este nivel (para localizarlo en Grafana)
  date +%H:%M:%S
  # Lanzo ab y me quedo solo con las líneas importantes del resultado
  ab -n $N -c $C $URL | grep -E 'Concurrency Level|Time taken|Complete requests|Failed requests|Non-2xx|Requests per second|Time per request|^ +(50|95|99|100)%'
  # Pausa de 60 segundos para separar los escalones en las gráficas
  sleep 60
done
echo "=== Fin de la prueba ==="
date +%H:%M:%S
