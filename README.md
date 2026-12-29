# Radar de dominios

Herramienta para detectar dominios parecidos a los de entidades españolas, una técnica usada en campañas de phishing.

## Qué hace

Combina dos métodos:

1. **Variantes** (`recoger.sh` y `clasificar.py`): genera erratas, palabras gancho y otras terminaciones, comprueba cuáles están registradas y las clasifica según su DNS.
2. **Redirecciones** (`redirecciones.sh`): busca en urlscan.io análisis públicos que empiezan en otro dominio y acaban en la web oficial. Algunas webs de phishing redirigen así a parte de las visitas para no levantar sospechas.

## Uso

Requisitos: Docker, Python 3, curl y dig.

```bash
# Método 1: variantes
bash recoger.sh
for E in $(cat entidades.txt); do echo "$E $(dig +short NS $E | head -1)"; done | grep -vE "cloudflare|akam|cdmon" > oficiales.txt
python3 clasificar.py

# Método 2: redirecciones
bash redirecciones.sh
```

Antes de clasificar hay que poner la fecha de la recogida en `clasificar.py`.

## Resultados (29/12/2026)

**Método 1:** 222 dominios parecidos registrados, de 10 entidades.

| Grupo | Dominios |
|---|---|
| Mismo DNS que la entidad | 13 |
| Aparcados o en venta | 42 |
| Sin resolver | 27 |
| Por revisar | 140 |

![Resumen por entidad](capturas/resumen.png)

**Método 2:** 19 dominios que redirigen a webs oficiales. Tres, registrados en diciembre de 2026, se notificaron a INCIBE-CERT como posible phishing. El método 1 no los había detectado.

## Limitaciones

- Que un dominio se parezca a otro no demuestra que sea fraudulento.
- Los nombres cortos (DGT, SEPE, AENA) generan muchas coincidencias casuales.
- El DNS no siempre permite saber si un dominio pertenece a la entidad.
- Es una foto de un solo día, y urlscan.io sin cuenta solo cubre los últimos 30 días.

## Ética

Solo se consulta información pública y no se visitan las webs. La lista de dominios no se publica.

## Herramientas

[dnstwist](https://github.com/elceef/dnstwist), [urlscan.io](https://urlscan.io), Docker, Bash y Python.
