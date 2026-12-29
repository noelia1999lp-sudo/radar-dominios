#!/bin/bash
# Busca dominios parecidos a los de cada entidad y guarda los resultados

FECHA=$(date +%F)
VARIANTES="omission,transposition,repetition,replacement,addition,hyphenation,dictionary,tld-swap"

# Carpeta del día
mkdir -p "datos/$FECHA"

# Recorre las entidades de la lista
for ENTIDAD in $(cat entidades.txt)
do
    # Dos pasadas, porque el DNS a veces falla
    for PASADA in 1 2
    do
        echo "Analizando $ENTIDAD (pasada $PASADA)..."
        docker run --rm -v "$PWD":/datos elceef/dnstwist --registered --format csv \
            --fuzzers "$VARIANTES" --dictionary /datos/palabras.txt --tld /datos/tld.txt \
            "$ENTIDAD" > "datos/$FECHA/${ENTIDAD}_$PASADA.csv"
    done
done

echo "Terminado. Dominios encontrados por archivo (sin la cabecera):"
for ARCHIVO in datos/$FECHA/*.csv
do
    echo "$ARCHIVO: $(tail -n +2 "$ARCHIVO" | wc -l)"
done
