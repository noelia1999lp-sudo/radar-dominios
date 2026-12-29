# Une las dos pasadas de cada entidad y clasifica los dominios encontrados
import csv
import os

FECHA = "2026-12-29"
CARPETA = "datos/" + FECHA
COLUMNAS = ["dns_a", "dns_aaaa", "dns_mx", "dns_ns"]
GRUPOS = ["mismo_dns", "aparcado", "sin_resolver", "revisar"]

# Servidores DNS de empresas que aparcan o revenden dominios
APARCADOS = ["park-my-domain", "abovedomains", "sedoparking", "parkingcrew",
             "namefind", "afternic", "kv-gmbh", "bodis", "parklogic"]

# Leer la lista de entidades
with open("entidades.txt") as archivo:
    entidades = archivo.read().split()

# Leer el servidor DNS oficial de cada entidad
oficiales = {}
with open("oficiales.txt") as archivo:
    for linea in archivo:
        partes = linea.split()
        if len(partes) == 2:
            # De ns3.correos.es. se queda con correos.es
            oficiales[partes[0]] = partes[1].rstrip(".").split(".", 1)[1]

resultados = []

for entidad in entidades:
    # 1. Unir las dos pasadas en un diccionario, sin repetir dominios
    dominios = {}
    for pasada in ["1", "2"]:
        ruta = CARPETA + "/" + entidad + "_" + pasada + ".csv"
        if not os.path.exists(ruta):
            print("Falta el archivo", ruta)
            continue
        with open(ruta) as archivo:
            for fila in csv.DictReader(archivo):
                nombre = fila["domain"]
                if nombre not in dominios:
                    dominios[nombre] = {"entidad": entidad, "dominio": nombre,
                                        "tipo": fila["fuzzer"], "pasadas": 0,
                                        "dns_a": "", "dns_aaaa": "",
                                        "dns_mx": "", "dns_ns": ""}
                dominios[nombre]["pasadas"] += 1
                # Guardar el dato si es válido (ni vacío ni error)
                for columna in COLUMNAS:
                    if fila.get(columna) and "!" not in fila[columna]:
                        dominios[nombre][columna] = fila[columna]

    # 2. Quitar el dominio verdadero, porque no es una imitación
    dominios.pop(entidad, None)
    dns_original = oficiales.get(entidad, "")
    print(entidad, "-> DNS oficial:", dns_original or "no encontrado")

    # 3. Clasificar cada dominio
    for datos in dominios.values():
        ns = datos["dns_ns"]
        datos["grupo"] = "revisar"
        if not any(datos[columna] for columna in COLUMNAS):
            datos["grupo"] = "sin_resolver"
        elif (dns_original and ns.endswith("." + dns_original)) or "." + entidad.split(".")[0] + "." in ns:
            datos["grupo"] = "mismo_dns"
        else:
            for empresa in APARCADOS:
                if empresa in ns:
                    datos["grupo"] = "aparcado"
        resultados.append(datos)

# 4. Guardar todo en un único archivo
os.makedirs("resultados", exist_ok=True)
salida = "resultados/clasificacion_" + FECHA + ".csv"
with open(salida, "w", newline="") as archivo:
    campos = ["entidad", "dominio", "tipo", "grupo", "pasadas"] + COLUMNAS
    escritor = csv.DictWriter(archivo, fieldnames=campos)
    escritor.writeheader()
    escritor.writerows(resultados)

# 5. Mostrar el resumen
print()
print("entidad".ljust(24), "total", *GRUPOS)
for entidad in entidades:
    grupos = [d["grupo"] for d in resultados if d["entidad"] == entidad]
    linea = entidad.ljust(24) + " " + str(len(grupos)).rjust(5)
    for grupo in GRUPOS:
        linea += " " + str(grupos.count(grupo)).rjust(len(grupo))
    print(linea)
print("Guardado en", salida)
