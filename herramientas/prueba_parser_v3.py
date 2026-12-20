"""Tests del parser de horarios v3 de embudo_actos (issue «reglas v3», specs S1-S3).

Casos obligatorios del issue: tabla «Casos de test». Correr con python 3.11:
python herramientas/prueba_parser_v3.py
"""

import sys

sys.path.insert(0, ".")

from embudo_actos.horarios import parse_rango

MIN = 60

CASOS_OK = [
    # S1: minutos opcionales en cada lado
    ("20 A 20:50", [(20 * MIN, 20 * MIN + 50)]),
    ("18  A 21.30 HS", [(18 * MIN, 21 * MIN + 30)]),
    ("13 A 16:20Hs.", [(13 * MIN, 16 * MIN + 20)]),
    ("19 A 19:50", [(19 * MIN, 19 * MIN + 50)]),
    # S1: formatos completos sin cambio
    ("14:50 A 16:50", [(14 * MIN + 50, 16 * MIN + 50)]),
    # S2: hora compacta de 4 digitos
    ("MA 07:30 HS A 0940 HS", [(7 * MIN + 30, 9 * MIN + 40)]),
]

CASOS_ILEGIBLES = [
    # S3: rango invertido
    "17:10 a 16:10",
    # S3: hora invalida
    "45:00 a 50:00",
    # S3: rango sin conector
    "11:40  12:40",
]

fallas = []
for txt, esperado in CASOS_OK:
    got = parse_rango(txt)
    if got != esperado:
        fallas.append(f"OK falla {txt!r}: esperado {esperado}, obtenido {got}")
for txt in CASOS_ILEGIBLES:
    got = parse_rango(txt)
    if got is not None:
        fallas.append(f"ILEGIBLE falla {txt!r}: esperado None, obtenido {got}")

# S1/S3: vacio y sin contenido tampoco son franjas
if parse_rango("") != []:
    fallas.append("vacio: esperado []")
if parse_rango(None) != []:
    fallas.append("None: esperado []")
if parse_rango("   ") != []:
    fallas.append("blancos: esperado []")

if fallas:
    print("RED: fallos del parser v3:")
    for f in fallas:
        print(" -", f)
    sys.exit(1)

print(
    f"GREEN: parser v3 OK ({len(CASOS_OK)} legibles + {len(CASOS_ILEGIBLES)} ilegibles + bordes)"
)
