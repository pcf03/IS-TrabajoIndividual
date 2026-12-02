#!/bin/bash
# Pruebas funcionales de la API de ServiceDesk, hechas a través de Nginx (HTTPS).
# Crea una incidencia de prueba y la borra al final. Uso: bash pruebas_funcionales.sh

BASE="${BASE:-https://127.0.0.1/api}"   # dirección de la API (por Nginx)
JSON="Content-Type: application/json"   # cabecera para mandar JSON
FALLOS=0                                # contador de pruebas fallidas
TMP=$(mktemp)                           # fichero temporal para guardar las respuestas

# Hace una petición con curl. Deja el cuerpo de la respuesta en $CUERPO y el código HTTP en $CODIGO.
# -k acepta el certificado autofirmado, -s modo silencioso, -o guarda el cuerpo, -w saca solo el código.
peticion() {
  CODIGO=$(curl -k -s -o "$TMP" -w "%{http_code}" "$@")
  CUERPO=$(cat "$TMP")
}

# Compara el código recibido ($CODIGO) con el esperado ($2) y lo muestra.
comprobar() {
  if [ "$CODIGO" = "$2" ]; then
    echo "OK     $1 (HTTP $CODIGO)"
  else
    echo "FALLO  $1 (esperado $2, recibido $CODIGO)"
    echo "       respuesta: $CUERPO"
    FALLOS=$((FALLOS + 1))
  fi
}

# Saca un dato de un JSON, por ejemplo: echo "$CUERPO" | dato "['id']"
dato() { python3 -c "import sys, json; print(json.load(sys.stdin)$1)"; }

echo "=== Pruebas funcionales ==="

# 1. Listar incidencias
peticion "$BASE/incidents"
comprobar "Listar incidencias" 200

# 2. Crear una incidencia
peticion -X POST "$BASE/incidents" -H "$JSON" \
  -d '{"title":"Prueba automatica","description":"Incidencia creada por el script de pruebas","priority":"alta"}'
comprobar "Crear una incidencia" 201
ID=$(echo "$CUERPO" | dato "['id']")
echo "       incidencia creada con id $ID"

# 3. Consultar la incidencia creada
peticion "$BASE/incidents/$ID"
comprobar "Consultar la incidencia $ID" 200

# 4. Modificar la incidencia (pasa a "en curso")
peticion -X PUT "$BASE/incidents/$ID" -H "$JSON" \
  -d '{"title":"Prueba automatica","description":"Incidencia creada por el script de pruebas","priority":"alta","status":"en curso"}'
comprobar "Modificar la incidencia $ID (estado: en curso)" 200
echo "       estado ahora: $(echo "$CUERPO" | dato "['status']")"

# 5. Buscar un usuario para el comentario (si no hay ninguno, se crea uno)
peticion "$BASE/users"
USUARIO=$(echo "$CUERPO" | dato "[0]['id']" 2>/dev/null)
if [ -z "$USUARIO" ]; then
  peticion -X POST "$BASE/users" -H "$JSON" -d '{"name":"Usuario de prueba","email":"prueba@servicedesk.test"}'
  comprobar "Crear un usuario de prueba" 201
  USUARIO=$(echo "$CUERPO" | dato "['id']")
fi
echo "       usuario para el comentario: $USUARIO"

# 6. Añadir un comentario y listar los comentarios
peticion -X POST "$BASE/incidents/$ID/comments" -H "$JSON" \
  -d "{\"user_id\":$USUARIO,\"comment\":\"Comentario de prueba\"}"
comprobar "Añadir un comentario a la incidencia $ID" 201
peticion "$BASE/incidents/$ID/comments"
comprobar "Listar los comentarios de la incidencia $ID" 200

# 7. Una petición incorrecta debe dar 400 (prioridad que no existe)
peticion -X POST "$BASE/incidents" -H "$JSON" \
  -d '{"title":"Prueba incorrecta","description":"x","priority":"urgentisima"}'
comprobar "Rechazar una prioridad que no existe" 400

# 8. Eliminar la incidencia y comprobar que ya no existe
peticion -X DELETE "$BASE/incidents/$ID"
comprobar "Eliminar la incidencia $ID" 204
peticion "$BASE/incidents/$ID"
comprobar "La incidencia $ID ya no existe" 404
peticion "$BASE/incidents/$ID/comments"
comprobar "Sus comentarios tampoco existen" 404

rm -f "$TMP"
echo "==========================="
if [ "$FALLOS" -eq 0 ]; then echo "Todas las pruebas han ido bien"; else echo "Pruebas fallidas: $FALLOS"; exit 1; fi