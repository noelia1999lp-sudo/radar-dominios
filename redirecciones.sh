#!/bin/bash
# Busca en urlscan dominios que acaban en la web oficial de cada entidad

SALIDA="datos/redirecciones_$(date +%F).csv"
echo "destino,fecha,dominio" > "$SALIDA"

for DESTINO in $(cat destinos.txt)
do
    echo "Buscando $DESTINO..."
    # Análisis que terminan en la web oficial pero empiezan en otro dominio
    curl -sG "https://urlscan.io/api/v1/search/" \
        --data-urlencode "q=page.domain:$DESTINO AND NOT task.domain:$DESTINO" \
        --data-urlencode "size=100" | python3 -c '
import json, sys
vistos = {}
for r in json.load(sys.stdin)["results"]:
    vistos[r["task"]["domain"]] = r["task"]["time"][:10]
for dominio in sorted(vistos):
    print(sys.argv[1], vistos[dominio], dominio, sep=",")
' "$DESTINO" >> "$SALIDA"
    # Pausa para no saturar el servicio
    sleep 2
done

cat "$SALIDA"
